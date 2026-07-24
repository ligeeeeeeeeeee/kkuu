# Contributing

Thanks for helping make ad-plan checks safer and easier to reuse.

1. Use synthetic or thoroughly anonymized test data.
2. Keep CSV support dependency-free.
3. Add tests for every new validation rule or header alias.
4. Run `python -m unittest discover -s tests -v` before opening a pull request.
5. Explain whether a proposed naming rule is a Meta platform requirement or a
   team convention. Team conventions should remain configurable.

Never commit customer data, access tokens, cookies, live account IDs, private
creative files, or exported performance reports.

