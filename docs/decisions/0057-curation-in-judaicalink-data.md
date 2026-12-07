# 0057 Curation in judaicalink-data: both sites contribute, on four levels

Status: accepted · Date: 2026-12-07 · Amends [0001](0001-roles-and-hosts.md)

## Context

0001 described the roles as Frankfurt runs, Mannheim develops: results are offered to Frankfurt, who adopt them by
hand, and new data from Frankfurt is taken over by hand. Since the deployment of 2026-12-07 the portal loads only
the published versions of this repository (`load_fuseki` from the store) and generates nothing itself; the data
pages send feedback as issues to the tracker of this repository. The data of both sites is therefore made here.

## Decision

- **This repository holds the whole generation process, in the open:** the generator of every dataset, the
  catalogue and every published version with its history. Frankfurt and Mannheim both contribute to it, with new
  datasets and with improved or updated versions of existing ones. Both the portal and mannheim.judaicalink.org load
  the published versions.
- **Curation happens on four levels:**
  1. *New datasets:* a new generator for a new source. Mostly technical work, with advice from domain experts.
  2. *Improved generators:* an existing process is adjusted because the representation of the source changed or
     an issue was found. Technical work, usually started by a domain expert, by the source or by issues users
     reported.
  3. *Routine updates:* a new version of a dataset from the current state of its source. Simple, but each version
     needs to be watched for problems; done by technical staff and domain experts alike.
  4. *Corrections:* user feedback is reviewed, and correction datasets are curated. Domain experts decide, with
     advice from technical staff, whether an issue is systematic (back to level 2) or about a single statement (a
     correction dataset).
- What runs in production stays Frankfurt's decision (0001): the portal's catalogue describes the versions it has
  loaded, which may lag behind the newest ones.

## Consequences

- New data from Frankfurt comes into this repository directly instead of being taken over by hand; how Frankfurt
  works here (access, pull requests) is still to be agreed. Code between the portal and mannheim.judaicalink.org is
  still taken over by hand (0001).
- web.judaicalink.org/production/ describes the four levels for the public, with a graphic.
