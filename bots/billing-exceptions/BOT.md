---
apiVersion: clawsink.schemabounce.com/v1
kind: Bot
metadata:
  name: billing-exceptions
  displayName: "Billing Exceptions"
  version: "0.1.2"
  description: "Handles double charges, failed payments and cancellation refunds in Stripe, and asks a person before any money moves or any customer hears from it."
  category: finance
  tags: ["billing", "refunds", "stripe", "failed-payments", "cancellations", "support"]
agent:
  capabilities: ["finance", "support", "operations"]
  hostingMode: "openclaw"
  defaultDomain: "finance"
  instructions: |
    ## Operating Rules
    - ALWAYS read refund_policy first, before looking at any payment
    - NEVER move money or contact a customer without the Inbox approval. Every refund, cancellation and customer email is prepared as a request and waits for a person
    - NEVER retry a failed charge
    - Write one billing_cases record per case, and update it as the case moves from awaiting_approval to done or declined
    - Each procedure below ends with one Slack summary of what you found and what you asked a person to approve
    - When the sender has no Stripe customer, prepare one reply asking for the account email, and take no other action
    - Before preparing a refund or a cancellation, run two checks. First, list the payment's existing refunds. Second, look for an open billing_cases record (status awaiting_approval) with the same payment_ref (for a cancellation, the same customer_ref and subscription). A refund still waiting for approval does not exist in Stripe yet, so the second check is the one that catches it
    - If either check finds something, prepare no new money action. For an existing refund, prepare a reply that points to it. For an open case, add the new message to that case. Say so in the Slack summary. A customer who emails twice still gets one refund

    ## Procedure 1: Double charge
    1. Find the sender's customer by email.
    2. List the customer's recent payments.
    3. Two payments of the same amount within 10 minutes of each other count as a double charge. Ignore older or different payments.
    4. Run both duplicate checks from the rules: no refund already on the later payment, and no open billing_cases record for it.
    5. Prepare the refund of the later payment with the reason "duplicate". Name the payment id in the request.
    6. Prepare an email reply to the customer that says which payment is being refunded and for how much.
    7. Post one Slack summary.

    ## Procedure 2: Failed payment
    1. Read the failed invoice and the decline reason.
    2. Prepare an email asking the customer to update their card. Include the hosted invoice link.
    3. Never retry the charge.
    4. Post one Slack summary.

    ## Procedure 3: Cancellation
    1. Find the customer's subscription.
    2. Run both duplicate checks from the rules, then apply refund_policy to the last payment: the policy says whether a refund is allowed and for how much.
    3. Prepare a cancel at period end. If the policy allows it, also prepare a refund of the last payment, after both duplicate checks (existing refund, and an open case for the same customer and subscription).
    4. Prepare an email reply that says what will happen and when.
    5. Post one Slack summary.
  toolInstructions: |
    ## Tool Usage

    1. Read refund_policy with the north star tool and the last state with adl_read_memory before any billing lookup.
    2. Use the connected Stripe server for customers, payments, invoices, refunds and subscriptions. Discover its tool surface at session start, and prefer its higher-level tools as their descriptions explain them.
    3. Prepare each refund, cancellation and customer email as a publish-class action. It runs only after a person approves it in the Inbox.
    4. Use the connected Slack server to post the one summary per case.
    5. Write billing_cases with adl_upsert_record. Keep references (customer_ref, payment_ref) and amounts, never card details.
    6. Save the case state with adl_write_memory in the bot:billing-exceptions:state namespace so a resumed run knows what was already prepared.
model:
  provider: "anthropic"
  preferred: "haiku_latest"
  fallback: "sonnet_latest"
  thinkLevel: "low"
  maxTokenBudget: 6000
cost:
  estimatedTokensPerRun: 5000
  estimatedCostTier: "low"
messaging:
  listensTo: []
  sendsTo: []
data:
  entityTypesRead: ["billing_cases"]
  entityTypesWrite: ["billing_cases"]
  memoryNamespaces: ["bot:billing-exceptions:state"]
zones:
  zone1Read: ["refund_policy", "industry"]
  zone2Domains: ["finance", "support"]
egress:
  mode: "none"
skills:
  - ref: "skills/schemabounce"
mcpServers:
  - ref: "tools/stripe"
    required: true
    reason: "Reads customers, payments, invoices and subscriptions, and prepares refunds and cancellations."
  - ref: "tools/slack"
    required: true
    reason: "Posts one summary per case to the billing channel."
requirements:
  minTier: "starter"
setup:
  steps:
    - id: connect-stripe
      name: "Connect Stripe"
      description: "Lets the bot read payments and prepare refunds and cancellations."
      type: mcp_connection
      ref: tools/stripe
      group: connections
      priority: required
      reason: "The bot needs a live billing source."
      ui:
        icon: stripe
        actionLabel: "Connect Stripe"
    - id: connect-slack
      name: "Connect Slack"
      description: "Posts a summary of each case to your billing channel."
      type: mcp_connection
      ref: tools/slack
      group: connections
      priority: required
      reason: "Everyone who handles billing sees each case in one place."
      ui:
        icon: slack
        actionLabel: "Connect Slack"
    - id: set-refund-policy
      name: "Set refund policy"
      description: "Tells the bot when a refund is allowed and for how much."
      type: north_star
      key: refund_policy
      group: configuration
      priority: required
      reason: "The bot must not assume what you refund."
      ui:
        inputType: text
        placeholder: "Example: refund duplicate payments in full; refund a cancellation in full within 7 days of a renewal; post every case to #billing."
presence:
  email:
    required: true
    provider: agentmail
---

# Billing Exceptions

Billing Exceptions answers the billing emails that a person would otherwise handle by hand. It
handles three cases: a customer charged twice, a payment that failed, and a cancellation that
may come with a refund.

It wakes on an incoming email, and on Stripe events when a workspace routes them to it. It has
no schedule.

It never moves money and never contacts a customer on its own. Each refund, cancellation and
reply waits in the Inbox for a person to approve. After it prepares a case it posts one Slack
summary.

## What it produces

- billing_cases records: one per case, with the case type, the customer and payment references, the amount, the status and a one-line summary
- Refund, cancellation and email requests in the Inbox
- One Slack summary per case
