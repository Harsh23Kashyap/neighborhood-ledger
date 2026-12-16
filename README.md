# Neighborhood Ledger

A chronological application of local-linear associative memory to historical bike-sharing demand. Inspect a day's estimate, compare regression rules and trace the signed weights back to earlier observations.

[Interactive study](https://harsh23kashyap.github.io/neighborhood-ledger/) · [Protocol](PROTOCOL.md) · [Findings](FINDINGS.md)

The source is Wang, Shi and Fox's *Test-time regression: a unifying framework for designing sequence models with associative memory*, JMLR 27(169), 2026. This study applies the local-regression view to a different task. Ridge regularization is established statistics; no new architecture or language-model improvement is claimed.

## Result

After an initial 128-day memory, all 603 subsequent daily records were evaluated with 11 fixed method/temperature combinations. At the predeclared inverse temperature of 2, adding a fixed slope ridge reduced mean squared error by 39,556.56 squared rentals compared with unpenalized local-linear regression. The paired month-bootstrap interval is **−135,943.99 to +14,009.66**, which includes zero. Ridge was better on 266 days and worse on 337. The RMSE comparison is 892.72 versus 914.61 rentals.

These are retrospective conditional estimates using realized same-day weather. They are not forecasts made before weather is known. One city, 2011–2012, and only 20 test months limit generalization. All comparisons, including simpler controls and secondary temperatures, remain available.

## Check the saved evidence

Python 3.12 and NumPy 2.4.4 are used for the release checks:

```sh
python -m pip install -r requirements.txt
python scripts/check_saved_study.py
python validate_site.py
node --check site/app.js
node --check site/presentation.js
python scripts/build_site.py
python -m http.server 8000 --directory _site
```

The first check runs the independent prediction oracle, analyzer and summary checker in a temporary directory. It uses saved outputs and does not rerun the experiment or overwrite its first results. The projection check compares every browser record and weight vector with the evidence. Open the local site at `http://localhost:8000/`.

The original runner is `study/run.py`. It intentionally refuses to overwrite `first-results/`. Its prospective hashes and first execution metadata are preserved; running a fresh experiment requires a separate scratch copy and a fresh output directory. No fresh execution is performed by CI. Numerical tolerances in the independent checker account for small platform differences, not model or data changes.

## First-run control failure

A pre-execution working-versus-committed byte check failed because Git had normalized the original CSV line endings. The shell incorrectly continued. The runner independently verified the prospectively frozen working-file hashes and completed its only pass. First outputs were preserved; original input bytes were committed afterward with explicit Git attributes. **The pre-execution committed-byte check did not pass.** See [the preserved failure](qa/first-execution-gate-failure.json). There was no outcome-based rerun or parameter adjustment.

## Data, application and checks

UCI Bike Sharing, Hadi Fanaee-T, DOI [10.24432/C5W894](https://doi.org/10.24432/C5W894), is distributed under CC BY 4.0 according to the official dataset page. The compact daily CSV and its original README are included unchanged. Attribute the associated Fanaee-T and Gama publication, DOI 10.1007/s13748-013-0040-3. The application's predictions and influence weights are derived from these observations. The source paper, data and font notices are in [THIRD_PARTY_NOTICES.md](site/THIRD_PARTY_NOTICES.md).

The site loads the overview and one selected day rather than the complete evidence file. It provides five estimator views, three predeclared temperatures, signed-weight and chronology plots, a finite weight walkthrough, context-specific local notes and JSON/Markdown review exports. Saved resources are checked against a pinned SHA-256 manifest. Page edits are local presentation changes, separate from the research records.

[PUBLIC_QA.md](PUBLIC_QA.md) distinguishes completed local browser checks from manual accessibility and hosted coverage gaps. No screen-reader, Lighthouse or PageSpeed certification is claimed. Public packaging uses an explicit runtime allowlist; private browser logs, source PDFs and intake records are excluded.

Study and viewer by Harsh Kashyap. No affiliation or endorsement by the source authors or institutions is implied.
