# Which construction guide brings in qualified projects?

The owned-land guide links to its editable construction budget. The lot-release guide links from the sale worksheet to a project review. The interest-reserve guide accepts an inquiry alongside the delay example and carries its label to the calculator and detailed review. The 100% LTC guide accepts a cash review after its funding-gap example and uses the builder-cash label on the calculator and detailed review. The draw-schedule guide uses the draw-interest label on links to the phased interest worksheet and construction review. Each path adds one public source label to the existing construction intake. The Netlify relay preserves that label in the Commercial lead’s CRM intake data. English and Spanish use the same labels. Untagged visits appear as unattributed. If JavaScript or privacy settings suppress attribution, the report can still count the construction inquiry when the relay identifies its form.

The lot-release, owned-land, term-sheet and draw-gap guides have their own bilingual review forms. The report counts same-page inquiries after a valid calculator edit in `after_tool_edit` and the staff-qualified subset in `qualified_after_tool_edit`. These counts are included in the guide totals. Only the source label carries to another page. An absent edit flag can reflect privacy settings or an earlier release. The calculator sends no balances, prices or terms.

## Record a decision

Use Stonehaven’s existing qualification definition: a team member has reviewed a real borrower’s product and state and confirmed the scenario is potentially financeable. On the CRM lead, add an internal activity note containing exactly **Construction qualified**, **Construction not qualified** or **Construction spam/test**. Put supporting case details in a separate note. To correct a decision, add a new decision note. The report uses the latest staff-authored decision. Form submissions, page edits and underwriting stages cannot set it.

## Compare the guides

From the website checkout, run the following with an authorized read-only CRM database connection in the normal PostgreSQL client environment. Replace the sample dates with the acquisition period. Keep the resulting counts in the private search review folder.

```sh
psql -X -v ON_ERROR_STOP=1 -v start=2026-11-24 -v stop=2026-12-22 -f scripts/reports/construction-guide-outcomes.sql
```

The first Eastern date is included and the second is excluded. Each CRM lead counts once under its saved originating construction form. Repeat deliveries deduplicated by the CRM do not earn a second credit. Identifiable QA, example-domain addresses and staff-marked spam/test records are excluded. The report includes leads awaiting a decision so recently acquired cohorts can be revisited as they mature. Tracking starts with deployment. Old leads without the construction form identifier cannot be reconstructed reliably.

The source describes a tagged guide journey. A shared link may retain its label. It does not establish a search query, an advertising channel or which visit caused the borrower to qualify. For site engagement, the existing inquiry-start and accepted generate_lead analytics events can carry the same guide labels where permitted. Only the private CRM report counts qualified outcomes. No borrower identifiers or worksheet figures are needed in analytics.

The working capital worksheet uses `draw-gap` for payment timing. The separate interest worksheet uses `draw-interest`. The development hub and spec home pages use `land-development` and `multi-spec` on both inquiry paths. No dollar inputs from the draw worksheet go to analytics or a lead record.
