# Build gate

> A build is not done until every line is true. A line you could not check is reported as unverified. A line that cannot apply to this job (no motion, no input field, a single static page) is reported as not applicable, with one reason.

- [ ] The work has numbered acceptance criteria, written before the code. Fails if they were written after.
- [ ] Each criterion is shown met, with where it was checked. Fails if any has no proof.
- [ ] There is a test for the logic or wording that changed. Fails if the change has none and a test was possible.
- [ ] The tests for the acceptance criteria were committed before the code. Fails unless git history shows that test commit first.
- [ ] Every acceptance criterion has a test. Fails if any has none and a test was possible.
- [ ] Type checks and the project's full local check pass. Fails on any error, or if the check was skipped.
- [ ] The same problem was searched for elsewhere, fixed there too, and listed.
- [ ] Checked on the real surface: the phone, the browser, the published site.
  Fails if only unit tests were run.
- [ ] Where sign-in, onboarding or links into the app are touched: the signed-out journey was run in a private window.
- [ ] If the build changed what a person sees: it was shot at 375x667, 390x844 and 1440 px, text contrast was measured against WCAG 2.1 AA, and where there was a mockup the built screen matches it at the same sizes. Fails if the screen changed and any of these was skipped.
- [ ] Every screen touched has loading, empty, full, error and slow-network states.
- [ ] Data rules are checked as signed out, as a member and as another member, where data is touched.
- [ ] No secret is in the client or in the diff. Fails on any key, token or password.
- [ ] No check, test or security rule was switched off to make it pass.
- [ ] Nothing was pushed to main, merged, deployed or migrated without the owner's OK.
- [ ] After release, each criterion was checked on the live product and what real users ran into was written in `studio/STATUS.md` or the report. Not applicable, with one reason, if nothing shipped.
- [ ] The report lists what is unverified and gives the owner's steps as commands.
- [ ] A reviewer that has not seen the work checked it against this gate; its blockers are fixed or listed as unverified.
