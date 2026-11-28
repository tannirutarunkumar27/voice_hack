# Indian dock receiving needs beyond a voice count: GRN workflow and downstream records

Method caveat for the report writer: WebFetch was blocked in this session (help.tallysolutions.com, tallysolutions.com, cajournal.icai.org and taxguru.in all failed DNS resolution). Every cited finding below comes from WebSearch result summaries, not from reading full pages. Page titles and URLs are real search hits, but exact wording, menu paths and field lists should be re-verified against the full page before they go into a spec. Vendor pages (Tally, BUSY, Zoho, Vyapar, etc.) are marketing/help copy and are flagged as such.

## 1. How a GRN / Material Receipt Note is produced today, and what fields it carries

### Takeaway
There is no statutory GRN format in India. It is an internal control document that each business lays out itself (paper register, Excel, or a Receipt Note / Purchase Challan voucher in Tally, BUSY or Marg). The common field set is consistent across sources: GRN no./date, supplier, PO no., supplier challan/invoice no., vehicle no., item, UoM, ordered / challan / received / accepted / rejected quantity, remarks, and receiver/inspector signatures. I found no source that measures how many small businesses use paper vs Excel vs software (see Gaps).

### Cited Findings
- GST prescribes the tax invoice, delivery challan and e-way bill, but not the GRN; a GRN is "your internal document, not a GST-mandated form" with no prescribed format. Typical fields cited: PO, challan or invoice reference, transporter vehicle number, e-way bill number. (Secondary/vendor blog.) — [AI Accountant](https://www.aiaccountant.com/blog/goods-received-note)
- A typical Indian GRN header records the supplier's delivery challan or invoice reference and the transporter's vehicle number, linking the GRN to the PO and supplier paperwork. Line columns commonly include ordered, received, accepted and rejected quantity, with quality status (accepted / rejected / pending), remarks, and signatures of receiver and inspector. — [Petpooja glossary](https://blog.petpooja.com/glossary/goods-receipt-note/), [Tally: What is GRN](https://tallysolutions.com/tally/what-is-grn/), [PackageX](https://packagex.io/blog/goods-receipt-note-grn), [InfraLens GRN format (stores)](https://infralens.in/formats/stores/grn-goods-received-note) (all vendor/template content; field lists come via search summaries)
- A sample India project-site GRN uses columns for delivery challan quantity, received, accepted and rejected quantity, plus remarks. This is a user-uploaded Scribd sample, so illustrative only. — [Scribd GRN format example](https://www.scribd.com/document/888014337/GRN-Format-Example)
- One source argues a delivery challan should not replace a GRN, because the challan records what the supplier says was sent, not what was actually received. — [AI Accountant](https://www.aiaccountant.com/blog/goods-received-note)
- Tally Prime: the Receipt Note voucher (the GRN equivalent) lets you pick an Order No. and auto-fills item, quantity, rate and amount. In Stock Item Allocations you choose or create a Tracking No. Tracking numbers must be enabled under F11 > Inventory features ("Use Tracking Numbers (Delivery / Receipt Notes)"). The Tracking No. links the Receipt Note to the later Purchase Invoice, and unmatched bills show in the Purchase Bill Pending report. A receipt note affects only inventory, not accounts. — [Tally help: Receipt Note Voucher (GRN)](https://help.tallysolutions.com/docs/te9rel64/Voucher_Entry/Inventory_Vouchers/Receipt_Note_Voucher_GRN.htm), [Tally help: tracking numbers](https://help.tallysolutions.com/article/te9rel53/Voucher_Entry/Advanced_Voucher_Entry/Using_Tracking_Numbers.htm) (official help pages, read via search summary)
- Tally also allows the reverse order: record the purchase invoice with a new tracking number first and reuse it when the receipt note is made later. — [Tally help: tracking numbers](https://help.tallysolutions.com/article/te9rel53/Voucher_Entry/Advanced_Voucher_Entry/Using_Tracking_Numbers.htm)
- BUSY: a GRN is called a "Purchase Challan" and is used when goods arrive before the supplier invoice. It is enabled via Administration > Configuration > Feature Options > Inventory, entered via "Mat. Rcvd. From Party", and later adjusted against the purchase voucher with "pending challan" (F11). A separate FAQ addresses GRNs not linking to purchase vouchers. — [BUSY FAQ: goods received but not yet invoiced](https://busy.in/faqs/how-do-you-account-for-inventory-goods-received-but-not-yet-invoiced-in-a-voucher-entry-answerid-38994/) (vendor help)
- Marg ERP: a Purchase Challan is "confirmation of delivery of the goods, for which purchase bill is created once confirmed" (Transactions > Purchase > Challan); challans can be held, and several challans can be loaded into a single purchase bill. I found no Marg page on a GRN numbering scheme or PO-to-challan receive. — [Marg Care: Hold Purchase Challan](https://care.margcompusoft.com/margerp/purchase/3713/1/How-to-Hold-Purchase-Challan), [Marg Care: load all purchase challans in a single bill](https://care.margcompusoft.com/margerp/purchase/183201/1/how-to-load-all-purchase-challan-in-single-purchase-bill-in-marg-software)
- Zoho Inventory: a "purchase receive" records goods against a purchase order, can be converted to a bill ("Convert to bill"), and can be linked to existing bills; Zoho's own pages are inconsistent on whether receives can be created against bills. — [Zoho Inventory: purchase receive](https://www.zoho.com/inventory/help/purchase-orders/purchase-receive.html), [Zoho Inventory: bill receive](https://www.zoho.com/in/inventory/kb/bill/bill-receive.html)
- Section 16(2)(b) CGST makes actual receipt of goods a condition for ITC. Commentary says the e-way bill and vehicle details are not the legal test, but where receipt is disputed the burden is on the recipient to prove receipt, so internal receiving records work as evidence. (Secondary commentary; case reference is second-hand.) — [TaxGuru: ITC under 16(2)(aa) and 16(2)(b)](https://taxguru.in/?p=1096229), [CA Club India: when an e-way bill fails but ITC survives](https://www.caclubindia.com/articles/when-an-eway-bill-fails-but-itc-survives-lessons-in-gst-interpretation-part-i-54723.asp), [GST Council Circular 241/2024](https://www.gstcouncil.gov.in/sites/default/files/2025-01/circular-no-241-2024.pdf) (primary; text not fully read)

### Inferences
- Because the "challan quantity" (what the supplier claims) and "received quantity" (what was counted) are separate columns in every format seen, a voice count tool that outputs only a received number leaves out the three-way comparison (ordered vs challan vs received) that makes a GRN useful.
- The GRN-before-invoice pattern is built into Tally (tracking numbers), BUSY (Purchase Challan) and Marg (Challan to Bill). A receiving tool therefore produces a document that accounting software expects to match later with a bill. The challan/invoice reference and the PO no. are the match keys.
- Photo of the supplier challan, vehicle no. and e-way bill no. are cheap to capture at the dock and support ITC receipt evidence, even though no law mandates them in the GRN.

### Gaps
- No data found on how many small Indian businesses use paper register vs Excel vs software for GRNs. All "paper register" statements here are inference from vendor positioning.
- No primary Marg doc on GRN fields; Zoho Books/Inventory India-specific GRN fields (vehicle no., challan no.) not confirmed.
- Field lists come from vendor/template pages via search summaries, not from full-page reading.

## 2. How Tally Prime imports data; minimum fields for an accountant-importable file

### Takeaway
TallyPrime imports vouchers from XML (all releases), Excel (from Release 4.0, with a column-mapping template) and JSON (from Release 7.0), via Import (Alt+O) > Transactions, or by HTTP POST of XML to the Tally port (9000). Masters (parties, ledgers, stock items, godowns, units) must already exist in the company or be imported first. I could not confirm from any source the exact XML structure or Excel columns for a Receipt Note voucher; a sample must be exported from the target Tally to confirm.

### Cited Findings
- XML: TallyPrime Release 3.0.1 and earlier imported only XML. Release 4.0+ imports Excel and XML. Release 7.0+ also imports JSON, with the same steps apart from choosing the file format. — [Tally help: Import Data (XML/JSON)](https://help.tallysolutions.com/import-data-from-xml-json/), [Tally help: Import Data into TallyPrime](https://help.tallysolutions.com/import-data/) (official; read via search summary)
- Excel import uses a mapping template that maps the user's columns to Tally fields; the template is saved under config > excelmaps in the install folder; up to 702 columns are considered. Layout options: "Ledger Details from Multiple Rows" or "Ledger Entries from Fixed Columns". Tally also provides downloadable sample Excel files. — [Tally help: Import of Data from Excel capabilities](https://help.tallysolutions.com/developer-reference/release-4/tdl-capabilities-on-import-of-excel-data/), [Tally help: map data from multiple rows/columns](https://help.tallysolutions.com/map-data-from-multiple-rows-columns/), [Tally help: sample Excel files for import](https://help.tallysolutions.com/download-sample-excel-files-with-data-for-import/)
- Mandatory fields stated for an accounting-voucher mapping: Voucher Type Name, Voucher Date, Voucher Number, Ledger Name, Ledger Amount. — [Tally help: getting started with importing data](https://help.tallysolutions.com/getting-started-with-importing-data-into-tallyprime/)
- Masters used by the vouchers must exist in the company (or be imported first). — [Tally help: Import Data into TallyPrime](https://help.tallysolutions.com/import-data/)
- XML programmatic import: POST to the Tally XML server (port 9000) with request type Import and data type Data; vouchers are a VOUCHER element with VCHTYPE and ACTION attributes (e.g. Create); for third-party data set a unique REMOTEID per voucher, otherwise re-importing the same file can duplicate vouchers. Errors are logged to Tally.imp in the Tally folder. — [Tally help: XML integration](https://help.tallysolutions.com/developer-reference/integration-capabilities/method-specific-integration/xml/), [Tally help: Understanding integration - transactions](https://help.tallysolutions.com/?p=149474), [Tally help: Importing vouchers](https://help.tallysolutions.com/docs/te9rel62/Data_Management/DM_Import_Vch.htm)
- Tally's sample inventory voucher XML shows ISINVOICE, ACTUALQTY and BILLEDQTY, GODOWNNAME and BATCHNAME in batch allocations. The search summary says this sample page has mismatched closing tags; treat as a field reference only. — [Tally help: Understanding integration - transactions](https://help.tallysolutions.com/?p=149474)
- Zoho Invoice documents an "Export to Tally XML" extension, an example of how another vendor targets Tally imports. — [Zoho Invoice: export Tally XML format](https://www.zoho.com/in/invoice/help/marketplace-extensions/export-tally-xml-format.md)

### Inferences
- A practical minimum for a file an accountant can import (to be verified against a sample export from the client's Tally): voucher type (Receipt Note), date, voucher/GRN number, party (supplier) name matching an existing ledger, and per line: stock item name matching an existing item, quantity, unit, rate, godown. Optional but useful: tracking number (to be reused by the purchase invoice), supplier challan no./date, order no., batch, narration.
- Rate: a receipt note is an inventory voucher, so rates may be known from the PO, or missing at the dock; the tool may need to leave rate blank or take it from the PO. Not verified from a source.
- Idempotency matters: keep a stable unique ID per GRN (REMOTEID in XML) so re-export does not duplicate.
- Export strategy: Excel is probably the more accountant-friendly format (a mapping template can be saved once), while XML/JSON suit one-click import. The report writer should recommend producing both, plus a plain CSV/PDF for non-Tally users (BUSY/Marg import paths not researched).

### Gaps
- No source confirmed Receipt Note as a supported voucher type for Excel import, its required columns, or the exact XML (VCHTYPE "Receipt Note" vs other tag) layout. Needs a sample export from a real TallyPrime (Receipt Note with tracking number) or Tally's sample Excel list.
- JSON import schema not examined.
- BUSY, Marg and Zoho import formats not researched (Marg import of external data not found).

## 3. Audit-trail expectations (Companies Act, 1 April 2023) and applicability to a small receiving tool

### Takeaway
The MCA requirement is in the proviso to Rule 3(1) of the Companies (Accounts) Rules, 2014: from financial years starting on or after 1 April 2023, a company using accounting software to keep books must use software with an audit trail (edit log) of each change, recording the date of the change, that cannot be disabled. It applies to companies of all sizes, and by secondary commentary not to proprietorships, partnerships or LLPs. It covers accounting software holding books of account, so a standalone receiving tool is probably outside the rule itself, but a company's auditor will test whatever feeds or touches the books. Good practice (who/when/what changed, no silent edits) is still worth building in.

### Cited Findings
- Effective date: applicable from 1 April 2023 after two deferrals (the proviso to Rule 3(1); G.S.R. 235(E) of 31 March 2022 deferred it to 1 April 2023). A Mondaq piece mentions 1 April 2021, which reflects a superseded date. — [Deloitte: mandatory accounting audit trail](https://www2.deloitte.com/content/dam/Deloitte/in/Documents/risk/in-ra-mandatory-accounting-audit-trail-feature.pdf), [TaxGuru practitioner's guide](https://taxguru.in/company-law/audit-trail-compliance-rule-3-1-rule-11-practitioners-guide.html), [Mondaq (older date)](https://www.mondaq.com/india/corporate-and-company-law/1054092/amendment-in-rule-3-of-companies-accounts-rule)
- Content of the requirement: audit trail of each transaction, edit log of each change with the date it was made, and the audit trail feature cannot be disabled. — [TaxGuru practitioner's guide](https://taxguru.in/company-law/audit-trail-compliance-rule-3-1-rule-11-practitioners-guide.html), [Taxmann FAQs](https://www.taxmann.com/post/blog/faqs-statutory-auditors-duty-to-report-audit-trails)
- Scope per ICAI: only changes to books of account require the audit trail, not every change in the software; it applies where accounting data is maintained using accounting software, and extends to third-party/outsourced providers' software, with the provider expected to have adequate controls. — [CA Journal (ICAI): Audit Trail requirements and responsibilities](https://cajournal.icai.org/article-details/audit-trail-requirements-responsibilities), [ICAI Revised 2024 Implementation Guide on Reporting of Audit Trail](https://www.eirc-icai.org/uploads/background_materials/Revised%202024_Implementation%20Guide%20on%20Reporting%20of%20Audit%20Trail%20(1)_1712114860.pdf) (primary, not read in full)
- Auditor reporting duty arises from Rule 11(g) of the Companies (Audit and Auditors) Rules, 2014; the ICAI guide covers it. — [ICAI Rule 11(g) background material](https://www.eirc-icai.org/uploads/background_materials/REPORTING%20UNDER%20RULE%2011(g)%20of%20the%20Companies%20(Audit%20&%20Auditors)%20Rules,%202014%20(1)%20(4)_1712134060.pdf)
- Size: commentary says the requirement applies to all companies irrespective of size, including small companies, section 8, OPC and others. — [ClearTax: audit trail applicability](https://cleartax.in/s/audit-trail-applicability), [India Briefing](https://www.india-briefing.com/news/india-mandates-audit-trail-compliance-for-all-companies-explainer-key-obligations-34837.html/)
- Non-companies: commentary (TaxGuru, Calcguru) says LLPs, partnership firms and sole proprietorships are outside the proviso. These are secondary sources, not the gazette text. — [TaxGuru: demystifying audit trail](https://taxguru.in/company-law/demystifying-audit-trail-edit-log.html), [Calcguru](https://calcguru.in/?p=9862)
- Vendor view: Tally says its Edit Log is on by default and cannot be disabled (marketing). — [Tally: key requirements of audit trail rule](https://tallysolutions.com/accounting/key-requirements-of-audit-trail-rule-issued-by-mca), [Tally: Audit Trail (Edit Log) in TallyPrime](https://tallysolutions.com/tally/audit-trail-in-tallyprime)
- ICAI-flagged open issue: defining what counts as a "change" for the edit log. — [Taxmann: challenges in implementing audit trail](https://www.taxmann.com/post/blog/challenges-in-implementation-and-application-of-accounting-software-with-audit-trail/)

### Inferences
- A standalone receiving app is probably not "accounting software" under the rule. I found no source stating whether feeder/peripheral systems are in scope, so this is an inference, and I could not find an ICAI statement either way. A statutory auditor may still ask how receiving data entered the books, so provenance (who counted, when, device, edits kept) strengthens the client's position.
- Even where not legally required, the sensible design is an append-only event log: original count, each correction as a new entry with user, timestamp, reason, and the prior value; no delete; exports stamped with a record ID and version.
- The tool's customers are mostly SME manufacturers and distributors, many of them proprietorships or partnerships (not covered), but company-form SMEs (Pvt Ltd) are covered and will care.

### Gaps
- No primary-source reading of the rule text or of the ICAI guide section on interfaces/peripheral systems (fetch blocked). I did not find a statement on whether a receiving or inventory module outside the ledger software is in scope.
- Non-company exclusion is from secondary commentary only.
- GST law's separate record retention rules (e.g. Section 36 CGST, 72 months) not researched here.

## 4. Supplier catalogue / item master: aliases, units, conversions, SKU codes

### Takeaway
Indian accounting/inventory tools handle multiple units through a main unit plus alternate (and sometimes packaging) unit with a conversion factor (e.g. 1 bag = 100 kg in Tally, three units in BUSY). Building-material trade involves bag/tonne/quintal/bori conversions, and a fixed conversion can be wrong where bag weights vary. I found no source on item aliases or on bori/quintal specifically.

### Cited Findings
- BUSY supports up to three units per item (main, alternate, packaging), each with a conversion factor. — [BUSY: multiple unit inventory management](https://busy.in/accounting-software/multiple-unit-inventory-management/) (vendor)
- Tally uses alternate units with a fixed or non-fixed conversion (example: 1 bag = 100 kg); a third-party TDL listing exists to override the fixed unit conversion, implying the standard fixed conversion is limiting in some trades. — [IndiaMART listing: override fixed unit conversions TDL](https://m.indiamart.com/proddetail/override-fixed-unit-conversisons-tdl-in-tally-prime-2850209817112.html) (marketplace listing; weak source)
- Zoho Inventory has a unit-conversion settings page. — [Zoho Inventory: unit conversion](https://www.zoho.com/us/inventory/help/settings/unit-conversion.html)
- Building-material billing vendors market bag/box/kg/tonne conversion (e.g. cement bought by bag or tonne). — [BillClap: hardware stores](https://www.billclap.com/billing-software-for-hardware-stores), [Vyapar: construction](https://vyaparapp.in/free/inventory-management-software/construction) (vendor marketing)
- Tally's Receipt Note imports require stock item names to match existing masters (masters must exist before voucher import). — [Tally help: Import Data into TallyPrime](https://help.tallysolutions.com/import-data/)

### Inferences
- Because import requires exact master names, the item catalogue needs a canonical name per item that matches the accountant's Tally/BUSY master, with spoken or local aliases (Hindi/Gujarati/Marathi trade names, abbreviations, brand shorthand) mapping to it. This is inference from the import constraint, not from a source.
- Each item needs: canonical name, aliases, base unit, alternate units with conversion (bag to kg, bundle/pcs to tonne for TMT, quintal = 100 kg and tonne = 1,000 kg as standard metric facts), optional SKU/HSN code, and per-supplier overrides (supplier's pack size, bag weight) since conversion can vary by brand or supplier.
- "Bori" (sack) is a local, non-standard unit, so its kg weight is item-specific; do not assume a fixed conversion.

### Gaps
- No source found on item-alias handling in Indian software, or on bori/quintal conventions by trade; HSN-code/SKU practice for small distributors not covered.
- Supplier-specific catalogue (supplier item code to own SKU) practice not found.

## 5. Offline / poor-connectivity realities and what storekeepers actually do

### Takeaway
Vendor sources say offline-first (capture on device, sync later, idempotent posting) is a core requirement for Indian warehouse apps, and that WhatsApp is near-universal among small traders. I found no independent, India-specific study of storekeeper practices (photos of challan, WhatsApp messages, handwritten registers), so those behaviors are anecdotal/inferred here.

### Cited Findings
- A vendor blog states warehouse connectivity in India is unreliable and treats offline-first design as a requirement; it also notes many Indian grocery chains run on Vyapar, Marg or TallyPrime, which are built for billing/accounting, not warehouse workflow. (Vendor marketing.) — [Commmerce: Indian grocery chains and WMS](https://commmerce.com/blog/how-indian-grocery-chains-fix-warehouse-dispatch-delays-wms/), [Commmerce: WMS software India](https://commmerce.com/blog/wms-software-india-fix-warehouse-chaos-multi-store-chains/)
- Offline design pattern (capture locally, batch and post when online, idempotent to avoid duplicates) is described by warehouse-app vendors. — [Cleverence: offline warehouse scanning](https://www.cleverence.com/solutions/offline-warehouse-scanning/), [Cleverence: how to offline warehouse](https://www.cleverence.com/amp/articles/business-blogs/how-to-offline-warehouse-4931/) (vendor; not India-specific)
- Apps needing constant connection are described as freezing or slow in practice. — [Pillir: why warehouse apps fail in real operations](https://www.pillir.io/edgeucation-center/blog/why-warehouse-apps-fail-in-real-operations) (vendor blog)
- A B2B commentary says WhatsApp adoption among kirana owners is "essentially 100%" and proposes a WhatsApp photo plus invoice upload flow. (Vendor proposal, not measured practice.) — [Richautomate: WhatsApp B2B FMCG distribution India 2026](https://richautomate.in/blog/whatsapp-b2b-fmcg-distribution-india-2026)
- Billing apps (Vyapar) market sharing challans/POs by WhatsApp, indicating WhatsApp is the normal document-sharing channel. — [Vyapar: inventory management software](https://vyaparapp.in/free/inventory-management-software)

### Inferences
- A receiving tool should work with zero connectivity (local storage of counts, photos and signatures), sync later, and use idempotent IDs so a retry does not duplicate a GRN.
- Output should be shareable on WhatsApp (image/PDF of the GRN plus a text summary) since that is where supplier and owner conversations already happen, in addition to Tally/Excel export.
- Storekeepers' photographing of challans is a plausible, low-cost step to support (attach challan photo to GRN). Not documented by a source.

### Gaps
- No independent evidence on dock/godown connectivity levels, device types (shared Android phone?), language/literacy, or actual paper-register practice. This needs field interviews rather than desk research.

## 6. Shortage/damage handling: claim windows, photo evidence, what makes a supplier accept

### Takeaway
There is no single universal claim window. Statutory notice for road carriers (Carriers Act 1865, s.10) is six months by the section heading; railway claims have their own limits; contractual consignment-note terms and insurance policies can be much shorter (examples: 30 days from booking in one case; 7 days to notify the insurer in one guideline). What consistently matters is a contemporaneous written record: a remark on the lorry receipt (LR) signed by the driver, a transporter-issued shortage/damage certificate, and supporting documents (invoice, packing list, LR copy). Photo evidence is plausible support but I found no source addressing it.

### Cited Findings
- Carriers Act, 1865, Section 10 is headed "Notice of loss or injury to be given within six months." Section 9 relieves the claimant from proving carrier negligence. — [Carriers Act 1865 text (oocities mirror)](https://www.oocities.org/chamberpractice/c5.htm), [Section 9, Advocatekhoj](https://www.advocatekhoj.com/library/bareacts/carriers/9.php) (unofficial mirrors; verify against India Code)
- In one Madras High Court matter (AS 692 of 2005) the trial court held failure to give s.10 notice not fatal where no loss occurred, and a consignment-note clause required notice within 30 days of booking. (Trial-level finding as recorded; appellate outcome not confirmed.) — [Indian Kanoon doc 124782256](https://future.indiankanoon.org/doc/124782256/)
- An insurance claims guideline advises: endorse the LR with the condition of goods at door delivery and get the driver/carrier representative to sign; if loss is found at the transporter's premises, take open delivery; supporting documents include claim form, invoice, packing list, LR copy and the transporter's damage/shortage certificate; notify the insurer within 7 days of the truck's arrival. (SlideShare deck; verify against the actual policy.) — [Guidelines on insurance claims (SlideShare)](https://de.slideshare.net/thiruvalishrinivaasan/guidelines-on-insurance-claims)
- Courts: a shortage certificate alone is not enough; the claimant must prove actual loss. A Railway Claims Tribunal ruling relied on a "said to contain" receipt and rejected a claim where actual-shortage remarks were not allowed. Timely written notice is a common defence. Railway claims have statutory time limits (Railways Act s.78-B). — [Indian Kanoon: doc 1639390](https://future.indiankanoon.org/doc/1639390/), [Indian Kanoon: doc 498928](https://future.indiankanoon.org/doc/498928/) (case summaries via search; read individual judgments before citing)

### Inferences
- A good rejection or shortage record at the dock should capture at receipt: LR/consignment no., vehicle no., driver name/signature on a remark, the declared (challan) quantity vs counted quantity, timestamped photos of the damage, seals, packaging and the vehicle, and a clear reason code. Then it should generate a claim-ready packet (GRN, photos, challan photo) for the supplier or transporter.
- Because windows can be as short as days (policy/consignment-note terms), a tool that flags "claim due by" dates per supplier would be useful, but each supplier's terms must be configurable; I found no universal rule.
- "Said to contain" or sealed-load remarks cut the other way: a supplier or carrier may accept shortage claims more readily when the count was done at the dock in front of the driver, which supports doing the count at unloading and not afterwards. (Inference from the court findings above.)

### Gaps
- I found no trade-specific evidence (cement, steel, FMCG, pharma) on typical supplier-side claim windows, no source on what supplier accounting teams accept as an objection (debit note vs credit note practice, photo vs signed remark), and nothing on photo/metadata evidentiary weight in India.
- Mapping to GST credit-note/debit-note handling for rejected goods was not researched.
- Carriers Act text is from unofficial mirrors; limitation periods under the Limitation Act, the Railways Act s.78-B (time limit) and contractual terms were not verified.
