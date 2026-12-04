from odoo import Command
from odoo.addons.l10n_uy_edi.tests.common import TestUyEdi
from odoo.tests import tagged


@tagged("-at_install", "post_install", "post_install_l10n")
class TestUyInterCompanyInvoice(TestUyEdi):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company_uy.l10n_uy_edi_ucfe_env = "demo"
        cls.company_b = cls.setup_other_company(name="(UY) Intercompany Partner", vat="218435730016")["company"]
        cls.env.user.company_ids |= cls.company_b
        cls.company_b.partner_id.write(
            {
                "l10n_latam_identification_type_id": cls.env.ref("l10n_uy.it_rut").id,
                "street": "Bach 0",
                "city": "Aeroparque",
                "state_id": cls.env.ref("base.state_uy_02").id,
            }
        )
        (cls.company_uy + cls.company_b).write({"intercompany_generate_bills_refund": True})

    def _post_intercompany_invoice(self):
        invoice = self._create_move(
            partner_id=self.company_b.partner_id.id,
            invoice_line_ids=[Command.create({"product_id": self.service_vat_22.id, "price_unit": 100.0})],
        )
        # Post without sending the CFE (l10n_uy_ux sends it on post), to check the bill created in between
        invoice.with_context(l10n_uy_skip_edi_send=True).action_post()
        bill = self.env["account.move"].sudo().search([("auto_invoice_id", "=", invoice.id)])
        self.assertEqual(len(bill), 1)
        return invoice, bill

    def test_intercompany_bill_gets_number_after_cfe(self):
        """The intercompany vendor bill does not take the provisional number of the e-invoice, and gets the
        definitive one when the CFE is accepted."""
        invoice, bill = self._post_intercompany_invoice()
        self.assertEqual(invoice.name, "* %s" % invoice.id)
        self.assertFalse(bill.l10n_latam_document_number)

        invoice._l10n_uy_edi_send()

        self.assertEqual(invoice.l10n_uy_edi_cfe_state, "accepted", invoice.l10n_uy_edi_error)
        self.assertEqual(bill.l10n_latam_document_type_id, invoice.l10n_latam_document_type_id)
        self.assertEqual(bill.l10n_latam_document_number, invoice.l10n_latam_document_number)
        self.assertEqual(bill.ref, invoice.name)

    def test_intercompany_posted_bill_not_updated(self):
        """A vendor bill that is no longer in draft is left untouched."""
        invoice, bill = self._post_intercompany_invoice()
        bill.write({"l10n_latam_document_number": "A0000001"})
        bill.with_company(bill.company_id).action_post()

        invoice._l10n_uy_edi_send()

        self.assertEqual(invoice.l10n_uy_edi_cfe_state, "accepted", invoice.l10n_uy_edi_error)
        self.assertEqual(bill.l10n_latam_document_number, "A0000001")
