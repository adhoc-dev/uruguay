.. image:: https://img.shields.io/badge/licence-LGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/lgpl-3.0-standalone.html
   :alt: License: LGPL-3

============================
Uruguay - Intercompany Rules
============================

Makes the automatic intercompany vendor bills work with Uruguayan electronic invoices.

``l10n_latam_invoice_document_inter_company_rules`` copies the document number of the customer invoice to the
vendor bill generated in the other company. The bill is created while the invoice is being posted, and at that
moment a Uruguayan e-invoice still has its provisional name (``* <id>``) because the definitive number is only
assigned when the CFE is sent to DGI. Copying that number makes the vendor bill fail the e-invoice number format
and blocks the posting of the customer invoice.

This module:

* Creates the intercompany vendor bill without document type and number while the e-invoice is not yet sent.
* Once DGI receives or accepts the CFE, copies the definitive document type and number (and the reference) to the
  intercompany vendor bills that are still in draft.

Known issues / Roadmap
======================

* If the target company creates the intercompany documents as posted, the vendor bill still cannot be posted
  without a document number. This already happened before the document number was copied.

Credits
=======

Contributors
------------

* ADHOC

Maintainer
----------

This module is maintained by ADHOC
