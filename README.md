# Two AWS architectures for generative AI security

An application can receive a valid HTTPS request, authenticate the caller, and still disclose the wrong document to a model. These two reference designs examine different parts of that request. The first follows content and permissions through the application. The second follows packets and service identities through a VPC.

| Design review | Decision it supports |
| --- | --- |
| [Application-layer protection](application-layer.md) | Which component can reject a request, limit retrieved content, or authorize a tool? |
| [Network defense in depth](network-defense.md) | Which routes and policies allow a private workload to invoke Amazon Bedrock? |

The diagrams are original interpretations of the AWS reference patterns *Minimize Layer 7 Generative AI Threats* and *Gen AI Network Defense in Depth*. The verification tables specify expected behavior for a future deployment.

## Review the private inference configuration

[CloudFormation template](private-inference.template.json) · [Verification and evidence record](validation.md) · [Structural tests](test_template.py)
