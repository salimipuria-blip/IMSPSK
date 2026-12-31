# Apmix

- `custom.apmix` connects Muse to the Apmix API at `api.apmix.ai` with the registered API key credential.

- The verified helper is `managed-runtime/custom-connectors/custom.apmix/bin/test_hy4.py`. It sends one small chat completion request to `hy4-flash-free`.

## Connect

- Reuse these registered details to reconnect:

```json
{
  "provider": "apmix",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.apmix.ai"]
}
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py` and attach a surrogate that Muse swaps for the real credential on an approved request to `api.apmix.ai`.

- Never put a key in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

## Test Hy4 Flash

- Run the verified small request:

```text
python3 managed-runtime/custom-connectors/custom.apmix/bin/test_hy4.py
```

- The helper asks for exactly `OK` with `max_tokens` set to 16 and prints the JSON response with usage fields.

## Recover from errors

- On a 401 or 403, confirm that the helper attached the credential and that the host and placement match the registered details before reconnecting.

- After a failed or timed-out request, check the current state before trying again because the first request may have completed.

## Limits

- Only the small `hy4-flash-free` chat completion test is verified. Other Apmix operations are untested.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
