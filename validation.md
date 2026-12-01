# Private inference validation

[CloudFormation example](private-inference.template.json) scopes an interface endpoint to a single AWS commercial-region Bedrock foundation model supporting direct invocation. Supply an existing VPC with DNS support and DNS hostnames, one private subnet per selected availability zone, an application security group, a role ARN and model ARN. It creates an endpoint and a security group. It does not create an identity policy, model subscription, firewall, workload, or route table. Interface endpoints incur charges when deployed.

| Check | Evidence to record | Expected result |
| --- | --- | --- |
| Private DNS | From the intended workload, resolve the regional Bedrock Runtime hostname and compare the IPs to the endpoint ENIs. | Resolved addresses match private addresses assigned to those ENIs. |
| Approved request | Record caller role, model identifier, endpoint, response status and AWS request ID for a supported harmless request. | Request succeeds if the role, endpoint policy, model access and security groups permit it. |
| Unapproved model | Keep the same caller, endpoint and connection. Select a model otherwise allowed by the test identity but excluded from the endpoint policy. | A service authorization denial with a request ID distinguishes this result from a network timeout. |
| Off-path use | Review identity or organization policy for an explicit approved endpoint condition. | The template alone restricts traffic using this endpoint. Other paths require an independent IAM boundary. |

## Evidence record

The checks above are acceptance criteria. No AWS resources were created for this example. For each real observation record UTC timestamp, environment alias, caller role, DNS or HTTP result, request ID where applicable, expected result and reviewer interpretation. Redact account IDs and identifiers before sharing. Keep permission failures, missing model entitlement, unsupported inference mode, and connectivity failures separate.

Run `python -m unittest discover -v` for structural regression tests against the JSON template. Static tests do not verify DNS or authorization in an AWS account.
