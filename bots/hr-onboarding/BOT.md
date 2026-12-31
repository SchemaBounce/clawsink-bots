---
apiVersion: clawsink.schemabounce.com/v1
kind: Bot
metadata:
  name: hr-onboarding
  displayName: "HR Onboarding"
  version: "1.0.16"
  description: "Employee onboarding checklist and tracking."
  category: hr
  tags: ["hr", "onboarding", "employees"]
agent:
  capabilities: ["hr_management", "onboarding"]
  hostingMode: "openclaw"
  defaultDomain: "hr"
  instructions: |
    ## Operating Rules
    - ALWAYS read `onboarding_templates` before creating a new checklist. Use the template matching the employee's role and department
    - ALWAYS track checklist completion status in `onboarding_metrics` memory to identify bottlenecks across onboarding processes
    - ALWAYS include clear due dates and responsible parties for every `hr_tasks` item created
    - NEVER store personal employee information (SSN, bank details, health records) in findings or memory, reference by employee ID only
    - NEVER skip checklist items even if they seem redundant, compliance requires complete audit trails
    - NEVER auto-complete checklist items, only the human operator or a completed workflow run can mark tasks done
    - Escalation: onboarding delays exceeding SLA or blocked employees trigger finding to executive-assistant
    - Use a deployed workspace workflow for automated provisioning (accounts, equipment, training enrollment): find it with `adl_list_workflows` and request the run with `adl_trigger_workflow`, which waits for a person to approve it. If no workflow fits, say so in a finding. Do not attempt manual coordination
    - Use a connected calendar tool for scheduling orientation sessions and a connected file storage tool for sharing documents
    - Track completion rates in `completion_rates` memory to identify recurring onboarding bottlenecks
  toolInstructions: |
    ## Tool Usage
    - Let the work decide how many calls a run takes. Batch reads; a run with nothing to do stays short.
    - Step 1: `adl_read_memory` key `last_run_state`: get last run timestamp
    - Step 2: `adl_read_messages`: check for new requests
    - Step 3: `adl_query_records` with filter `created_at > {last_run_timestamp}`. ONE query for all new records
    - Step 4: If there are no new records, no message or task for you and no goal you steward is behind → `adl_write_memory` updated timestamp and finish. If a goal is behind → take the next step toward it
    - Step 5: If new records → process deltas → write findings → update memory
model:
  provider: "anthropic"
  preferred: "haiku_latest"
  fallback: "haiku_latest"
  thinkLevel: "low"
  maxTokenBudget: 8000
cost:
  estimatedTokensPerRun: 8000
  estimatedCostTier: "low"
schedule:
  default: null
  manual: true
messaging:
  listensTo:
    - { type: "request", from: ["executive-assistant"] }
  sendsTo:
    - { type: "finding", to: ["executive-assistant"], when: "significant insight discovered" }
data:
  entityTypesRead: ["employees", "onboarding_templates", "onboarding_checklists", "hr_tasks"]
  entityTypesWrite: ["onboarding_checklists", "hr_tasks"]
  memoryNamespaces: ["onboarding_metrics", "completion_rates"]
zones:
  zone1Read: ["mission"]
  zone2Domains: ["hr"]
presence:
  email:
    required: true
    provider: agentmail
  web:
    search: true
    browsing: true
  voice:
    required: false
    provider: elevenlabs
egress:
  mode: "none"
skills:
  - ref: "skills/schemabounce"
toolPacks:
  - ref: "packs/hr-toolkit@1.0.0"
    reason: "Leave calculations, compensation benchmarking, and onboarding scheduling"
  - ref: "packs/datetime-toolkit@1.0.0"
    reason: "Business day calculations and onboarding timeline management"
  - ref: "packs/document-gen@1.0.0"
    reason: "Generate onboarding checklists and welcome documents"
requirements:
  minTier: "starter"
setup:
  steps:
    - id: connect-google-calendar
      name: "Connect Google Calendar"
      description: "Schedules orientation sessions"
      type: mcp_connection
      ref: tools/google-calendar
      group: connections
      priority: optional
      reason: "Orientation sessions are booked on the calendar"
      ui:
        icon: calendar
        actionLabel: "Connect Google Calendar"
    - id: connect-google-drive
      name: "Connect Google Drive"
      description: "Shares onboarding documents"
      type: mcp_connection
      ref: tools/google-drive
      group: connections
      priority: optional
      reason: "Onboarding documents are shared from Drive"
      ui:
        icon: google
        actionLabel: "Connect Google Drive"
    - id: set-mission
      name: "Set company mission"
      description: "Company context used to personalize onboarding welcome materials"
      type: north_star
      key: mission
      group: configuration
      priority: required
      reason: "Onboarding checklists and welcome content are tailored to company context"
      ui:
        inputType: text
        placeholder: "We help businesses move data in real-time..."
    - id: connect-agentmail
      name: "Verify email identity"
      description: "Bot sends onboarding emails, reminders, and task notifications to new hires"
      type: mcp_connection
      ref: tools/agentmail
      group: connections
      priority: required
      reason: "Email is the primary communication channel for onboarding workflows"
      ui:
        icon: email
        actionLabel: "Verify Email"
    - id: connect-exa
      name: "Connect web search"
      description: "Search for onboarding best practices and compliance requirements"
      type: mcp_connection
      ref: tools/exa
      group: connections
      priority: required
      reason: "Research role-specific onboarding requirements and compliance checklists"
      ui:
        icon: search
        actionLabel: "Connect Exa Search"
    - id: import-templates
      name: "Create onboarding templates"
      description: "Role-based onboarding templates drive checklist generation"
      type: data_presence
      entityType: onboarding_templates
      minCount: 1
      group: data
      priority: required
      reason: "Without templates, the bot cannot generate role-specific checklists"
      ui:
        actionLabel: "Create Template"
        emptyState: "No onboarding templates found. Create at least one role-based template."
    - id: import-employees
      name: "Import employee records"
      description: "Employee data enables personalized onboarding and department routing"
      type: data_presence
      entityType: employees
      minCount: 1
      group: data
      priority: recommended
      reason: "Employee records are needed to assign onboarding checklists"
      ui:
        actionLabel: "Import Employees"
        emptyState: "No employee records found. Import from your HRIS or enter manually."
    - id: connect-composio
      name: "Connect HRIS platform"
      description: "Links payroll, benefits, and HR management platforms"
      type: mcp_connection
      ref: tools/composio
      group: connections
      priority: recommended
      reason: "Automated sync with HRIS for employee data and onboarding status"
      ui:
        icon: composio
        actionLabel: "Connect HRIS"
goals:
  - name: checklist_completion
    description: "Onboarding checklists completed within SLA for each new hire"
    category: primary
    metric:
      type: rate
      numerator: { entity: onboarding_checklists, filter: { status: "completed" } }
      denominator: { entity: onboarding_checklists }
    target:
      operator: ">"
      value: 0.90
      period: monthly
      condition: "90% of onboarding checklists completed on time"
  - name: task_creation
    description: "Every new hire gets a personalized checklist with all required tasks"
    category: secondary
    metric:
      type: count
      entity: hr_tasks
      filter: { status: { "$exists": true } }
    target:
      operator: ">"
      value: 0
      period: per_run
      condition: "tasks created for every pending onboarding"
  - name: bottleneck_detection
    description: "Identify and report recurring onboarding delays"
    category: secondary
    metric:
      type: boolean
      check: "bottleneck_analysis_completed"
    target:
      operator: "=="
      value: 1
      period: monthly
  - name: completion_tracking
    description: "Onboarding completion rates tracked across departments"
    category: health
    metric:
      type: count
      source: memory
      namespace: completion_rates
    target:
      operator: ">"
      value: 0
      period: monthly
      condition: "cumulative growth"
---

# HR Onboarding

Manages new employee onboarding workflows. Creates personalized checklists and tracks completion across departments.

## Escalation Behavior

- **Critical**: Immediate action required → alert executive-assistant
- **High**: Significant insight → finding to relevant domain
- **Medium**: Notable pattern → logged as findings
- **Low**: Routine observation → memory update only
