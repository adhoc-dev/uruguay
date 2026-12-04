from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def _inter_company_prepare_invoice_data(self, invoice_type):
        """The intercompany vendor bill is created while the source invoice is being posted. For Uruguayan
        e-invoices that is before the CFE is sent to DGI, so the name is still the provisional "* <id>" and the
        document number derived from it is not valid for the vendor bill document type. Do not copy it: the bill is
        created without document number and it is filled in once DGI returns the definitive one."""
        invoice_vals = super()._inter_company_prepare_invoice_data(invoice_type)
        if self.l10n_uy_edi_is_needed:
            invoice_vals.pop("l10n_latam_document_type_id", None)
            invoice_vals.pop("l10n_latam_document_number", None)
        return invoice_vals

    def _l10n_uy_edi_send(self):
        res = super()._l10n_uy_edi_send()
        self._l10n_uy_inter_company_update_bill_document_number()
        return res

    def _l10n_uy_inter_company_update_bill_document_number(self):
        """Copy the definitive CFE document number to the draft intercompany vendor bills generated from these
        invoices, under the same conditions used by l10n_latam_invoice_document_inter_company_rules."""
        invoices = self.filtered(
            lambda m: m.l10n_uy_edi_cfe_state in ("received", "accepted")
            and m.l10n_latam_document_type_id
            and m.l10n_latam_document_number
        )
        if not invoices:
            return
        bills = (
            self.sudo()
            .search([("auto_invoice_id", "in", invoices.ids), ("state", "=", "draft")])
            .filtered(lambda b: not b.l10n_latam_document_number)
        )
        for bill in bills:
            bill = bill.with_company(bill.company_id)
            invoice = bill.auto_invoice_id
            if not (
                bill.l10n_latam_use_documents
                and bill.l10n_latam_manual_document_number
                and invoice.l10n_latam_document_type_id in bill.l10n_latam_available_document_type_ids._origin
            ):
                continue
            vals = {
                "l10n_latam_document_type_id": invoice.l10n_latam_document_type_id.id,
                "l10n_latam_document_number": invoice.l10n_latam_document_number,
            }
            if bill.ref == "* %s" % invoice.id:
                vals["ref"] = invoice.name
            bill.write(vals)
