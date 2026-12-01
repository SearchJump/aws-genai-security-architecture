# Network defense in depth for Amazon Bedrock

**Design decision.** Give inference traffic a private destination that can be restricted to approved callers and model actions. Keep that route independent of the path used for software updates or other permitted internet dependencies.

```mermaid
flowchart TD
    U["Client"] --> E["CloudFront, Shield and WAF"]
    E --> I["VPC ingress inspection"]
    I --> L["Origin ALB"]
    L --> A["Application in private subnets"]
    A -->|Private DNS and TLS| V["Bedrock Runtime endpoint ENIs"]
    V -->|AWS PrivateLink| B["Amazon Bedrock Runtime"]
    A -->|Approved internet egress| W["Network Firewall endpoint"]
    W --> N["Public NAT gateway"]
    N --> G["Internet gateway"]
```

The diagram shows logical paths. In a multi-AZ deployment, give each participating zone the required endpoints and route tables. For a public origin with ingress inspection, the internet gateway edge route table steers origin traffic to a firewall endpoint. The ALB subnet routes return traffic back through the same inspection path. Dedicated firewall subnets support these explicit routes. For the illustrated inspect-before-NAT design, return routes from the NAT subnet to the application subnets must traverse the same zonal firewall endpoint. The origin ALB sends the application a request and receives the response on its existing connection.

| Traffic | Decision | Verification criterion |
| --- | --- | --- |
| Application to Bedrock | Enable private DNS for the regional `bedrock-runtime` interface endpoint. On the endpoint security group, admit TCP 443 only from the chosen workload security group. | The regional runtime name resolves to endpoint private IPs from the application. A permitted inference request succeeds from a subnet without a NAT default route. |
| Model access | Scope the runtime IAM role to required model resources and actions. Restrict the endpoint policy. Where a private path is mandatory, also restrict invocation outside the approved endpoint at the appropriate IAM boundary. | Try an allowed and a disallowed model against the same endpoint. An otherwise authorized call through an unapproved path should also be denied under the path restriction. |
| Application to the internet | Route explicitly approved outbound traffic through inspection, NAT and the internet gateway. Apply destination controls suited to the traffic. | Flow and firewall records identify the chosen egress path. Confirm the same path handles return traffic. |
| Public request to origin | Restrict who can reach the ALB and which targets accept its connections. Protect the chosen public entry point with a web ACL. | The application accepts traffic from the ALB. A direct origin request outside the intended path is rejected. |

PrivateLink supplies private network connectivity. IAM and endpoint policies govern API use. Bedrock Guardrails and application code handle model content. Additional workloads such as logging, storage or container pulls require their own endpoint or egress decisions.

**Service references** · [Bedrock VPC endpoints and policies](https://docs.aws.amazon.com/bedrock/latest/userguide/vpc-interface-endpoints.html) · [Network Firewall architectures](https://docs.aws.amazon.com/network-firewall/latest/developerguide/architectures.html)
