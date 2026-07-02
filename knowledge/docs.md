# Aurora Analytics — internal knowledge base (sample corpus)

Aurora Analytics is a self-hosted product-analytics platform. It ingests
clickstream events over HTTPS or Kafka, stores them in a columnar event
store, and exposes funnels, retention cohorts, and ad-hoc SQL through a
web console and a REST API.

The event ingestion service accepts batches of up to 5,000 events per
request. Each event requires a `user_id`, an `event_name`, and a
millisecond `timestamp`. Events older than 30 days are rejected by default;
the `backfill` flag on the ingestion endpoint lifts that restriction for
historical imports.

Retention policy: raw events are kept for 13 months on the standard plan
and 36 months on the enterprise plan. Aggregated rollups (daily counts per
event name and cohort) are kept indefinitely and are what the dashboard
funnels query by default.

The alerting module evaluates metric thresholds every five minutes.
Alerts can route to email, Slack webhooks, or PagerDuty. A single alert
rule may watch at most 20 metrics; beyond that, split the rule or use a
composite metric.

Query limits: the ad-hoc SQL editor enforces a 60-second execution timeout
and a 10 GB scan cap per query on shared clusters. Dedicated clusters have
no scan cap. Materialized views refresh hourly and are the recommended way
to keep dashboard queries under the timeout.

Single sign-on is available via SAML 2.0 and OIDC. SCIM provisioning is
enterprise-only. API keys are scoped per project and can be restricted to
read-only, ingest-only, or admin.
