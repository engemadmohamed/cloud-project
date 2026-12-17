# AI-assistance declaration

The project rules require us to declare and verify any generative-AI assistance. This is what we used and how we checked it.

**Tools:** Claude (Anthropic), used by the team during December 2026; ChatGPT, used by Youssef Mohammed Elbasosy to prepare his AWS contribution guide.

**What the AI helped with**
| Area | What the AI did | What we did |
|---|---|---|
| Proposal (Milestone A) | Drafted the text, tables and the diagram script | Chose the topic, supplied names and IDs, reviewed the content |
| Application code | Wrote the first version of the Flask app, `storage.py`, templates | Ran it locally, tested it, fixed bugs found |
| Docker files | Wrote `Dockerfile`, `compose.yaml`, `.env.example` | Built and ran them, read the design notes |
| AWS shell scripts (`aws/*.sh`) | Wrote them and fixed bugs after we pasted real error output | Ran every script in our own Learner Lab and collected the outputs |
| Documents (`docs/`) | Drafted the permission matrix, decision records, cost notes, test report | Checked every number against our evidence files, found sources, filled the TODOs |
| Troubleshooting | Explained errors we pasted (wrong disk in the snapshot test, `docker kill` vs restart policy, old zip) | Applied the fixes and re-ran the tests |
| Youssef's AWS contribution guide | ChatGPT helped review the repository structure and prepare the AWS contribution documentation | Checked the documentation against the project scripts and evidence files and committed the contribution guide to GitHub. |

**How we verified it**
* Every claimed result in `docs/test_report.md` points to an output file produced by running the script in our lab.
* Offline tests (moto) are labelled as code-logic checks only, not AWS results.
* Prices are marked as estimates until confirmed in the AWS Pricing Calculator.
* **TODO (each member):** write one sentence on which parts you personally ran and can explain.

| Member | Parts personally run / explained |
|---|---|
| Mohamed Essam Mohamed | TODO |
| Youssef Mohammed Elbasosy | Responsible for the AWS Compute and Networking area. Prepared the contribution guide and documented the VPC, public and private subnets, route tables, Internet Gateway, EC2, security groups, and network validation procedures. The team's network test results are documented in the project evidence.
| Emadaldin Mohamed Emad Aref | TODO |
| Mohamed Abdin Hegazy | TODO |
| Mohamed Mosad | TODO |
| Youssef Hesham | TODO |
