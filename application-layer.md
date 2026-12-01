# Application-layer protection for generative AI

**Design decision.** Place web request filtering at ingress, enforce document permissions before retrieval, and authorize tool execution in application code. A configuration that forwards every request accepted by the web ACL directly to a model would leave both the data and tool boundaries open.

```mermaid
flowchart TD
    U["Client"] --> E["CloudFront with AWS WAF"]
    E -->|Static content| S["Static origin"]
    E -->|Uncached API request| A["ALB and application"]
    A -->|Verified user context| R["Retrieval service"]
    R -->|Access filter| D["Document index"]
    D -->|Authorized passages| R
    R -->|Context| A
    A -->|Prompt and guardrail configuration| B["Amazon Bedrock"]
    B -->|Output or proposed action| A
    A -->|Tool request| T["Tool authorization"]
    T -->|Allowed action| F["Scoped function"]
```

This is one application path through the AWS pattern. An API Gateway backend or an authenticated AWS AppSync resolver can also call application logic. The component that builds the prompt needs explicit permission to invoke the model. Static objects can be cached at the edge. The application uses a separate cache behavior for personalized model responses with caching disabled.

| Boundary | What the design enforces | Example acceptance check |
| --- | --- | --- |
| Web ingress | A web ACL filters HTTP requests and enforces rate rules. The origin accepts requests only along the intended ingress path. | A request matching a configured block rule stops before the application. Direct origin access is also restricted. |
| Retrieval | A verified identity supplies the tenant or clearance. The retriever applies that restriction in its data query, before ranking results are passed to the model. | Give two tenants equally relevant synthetic records. Inspect the actual retrieved IDs for each identity. |
| Model input and output | Mark user input for prompt-attack filtering as required by the Bedrock integration. Treat retrieved text as untrusted data. | Record the guardrail decision independently from the retrieval decision. An authorized document can still contain an untrusted instruction. |
| External action | The executor checks identity, tool, action and target. A model suggestion carries no authority by itself. | A read-only user requests a write. The result is a policy denial and zero downstream writes. |

For audit, correlate the request ID with the retrieval filter decision, model invocation, and any tool decision. Keep credentials, document text and raw prompts out of routine application logs.

**Service references** · [AWS WAF web ACLs](https://docs.aws.amazon.com/waf/latest/developerguide/web-acl.html) · [Bedrock prompt-attack filters](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-prompt-attack.html)
