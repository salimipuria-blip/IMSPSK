# AnyModel

- `custom.anymodel` connects Muse to AnyModel at `anymodel.org` with the registered API key credential.

- The helper is `managed-runtime/custom-connectors/custom.anymodel/bin/test_opus56.py`. It sends one small chat completion request to `cc/claude-opus-5-6`.

## Connect

- Reuse these registered details to reconnect:

```json
{
  "provider": "anymodel",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["anymodel.org"]
}
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py` and attach a surrogate that Muse swaps for the real credential on an approved request to `anymodel.org`.

- Never put a key in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

## Test Opus 5.6

- Run the small request:

```text
python3 managed-runtime/custom-connectors/custom.anymodel/bin/test_opus56.py
```

- The helper asks for exactly `OK` with `max_tokens` set to 16 and prints the JSON response with usage fields. It sets a browser User-Agent because the default Python agent received a 403.

- On 2026-12-26 the request reached AnyModel and returned 402 payment_required with a balance run out message. No model answer or usage was returned.

## Recover from errors

- On a 401 or 403, confirm that the helper attached the credential and that the host and placement match the registered details before reconnecting.

- On a 402, the account balance needs topping up or free tokens need claiming in AnyModel before retrying.

## Limits

- Only the small `cc/claude-opus-5-6` chat completion test is verified to reach billing. Other AnyModel operations are untested.

## Related skills

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.
