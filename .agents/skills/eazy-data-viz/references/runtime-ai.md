# Runtime AI and data boundaries

Use the skill to choose charts and write Python directly. Only use `edv.suggest()` when the user explicitly wants model-powered selection inside a Python app and the endpoint and information sharing are approved. Do not fetch an API key to use the skill itself.

## What the library does

- `edv.describe_dataframe(df)` runs locally. By default it profiles up to 20,000 leading rows, temporarily writes them to a CSV and attempts to remove that file, and returns a bounded description. It does not send an HTTP request.
- `edv.suggest(df, aspect)` sends the analysis prompt, data description, chart catalog, and output rules to an OpenAI-compatible `/chat/completions` endpoint (default DeepSeek). The request does not upload the input DataFrame or the temporary file as an attachment. **The description can contain real field names, example values, category values/frequencies, ranges, patterns, and other statistics.** Disabling mock previews is not anonymization; the simple profiling fallback also includes a first non-null example.
- A nonblank `data_desc=` replaces the automatic description. Supply a reviewed, allow-listed dictionary of permitted field names and types without samples or values when that is all the model needs. An empty or whitespace-only description falls back to automatic profiling. The prompt itself can also contain sensitive information.
- `show=False` only controls rendering. It does not suppress the model call. The result includes proposed charts, source, plan and warnings; check the resulting columns, aggregation, and period logic because normalization can substitute parameters or charts. Transport and non-JSON failures can still raise `LLMError`.
- HTML and Streamlit visualizations may deliver real values to the browser even without a model call. Remove restricted fields and aggregate or redact before creating the shareable visualization; hiding a table column or displaying Top N is not an access-control boundary.

## Safe development defaults

Use synthetic data and mocked model responses when testing the integration. Use direct chart calls when external calls are forbidden. Never place API keys in source, a notebook, a prompt, or an exported figure. Inspect `docs/api/suggest.md` in the repository or the installed function help if asked to configure the optional runtime integration.
