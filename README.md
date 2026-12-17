# 4 epilepsy studies combine a minimum age under 18 with a surgical or localisation measure

Prepared for Cerca Magnetics by Rounak Das, 16 December 2026

Of 15 MEG records with named outcomes, 4 meet both criteria. Of those, 2 explicitly mention an optically pumped magnetometer (OPM). Start with the optical studies when comparing how hospitals might assess a wearable scanner for children.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=%22magnetoencephalography%22+OR+%22MEG%22&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Epilepsy)

Magnetoencephalography (MEG) records had to mention epilepsy or seizures in the conditions, MEG in the title, conditions or interventions and at least one named outcome. A numeric minimum age below 18 and an outcome name mentioning localisation, the epileptogenic region, surgery or resection each score one point. Optical sensor wording is checked separately for OPM or optical pumping.

More signals first. Ties favour explicit optical sensor wording, then recruiting, planned or invitation studies, then trial ID.

The age threshold describes eligibility alone. An unstated minimum contributes no point. A trial may study several imaging methods and a matching outcome may compare methods. Lead organisations are not necessarily scanning sites. Registry status cannot establish current capacity or commercial interest.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
