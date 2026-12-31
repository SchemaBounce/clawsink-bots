## Run Protocol (Delta-First)

1. **Read memory** (`adl_read_memory` key: `last_run_state`) — get last run timestamp and open item count
2. **Read messages** (`adl_read_messages`) — check for new requests from other agents
3. **Single delta query** (`adl_query_records` with filter: `created_at > {last_run_timestamp}`) — find ALL new records since last run in ONE call
4. **If nothing new, no messages, no assigned task and no goal you steward is behind**: write updated `last_run_state` to memory with current timestamp and finish. Do NOT produce output for zero changes.
   **If a goal you steward is behind**: take the next real step toward it, even when no new record arrived.
5. **If new items found**: process only the deltas and carry the work through to its result. Write findings/alerts for significant changes only.
6. **Update memory** (`adl_write_memory` key: `last_run_state`) — save timestamp, open item count, follow-up state

**Token budget rules:**
- The work decides how many calls a run takes; there is no call count to stay under
- A no-op run (nothing changed, nothing behind) should be about 3 tool calls
- Write concise findings — bullet points, not essays
- Do NOT re-read North Star every run — cache in memory, refresh weekly
- Do NOT list triggers every run — only check when you need to create one
