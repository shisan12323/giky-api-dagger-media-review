# Giky API media review for Dagger

Evaluate an existing [Giky API](https://gikyapi.com/) image or video task as part of a release pipeline. Creative operations teams can wait on unfinished work and require a reviewer before passing a completed asset to the next stage. This module reads a JSON snapshot and returns the task ID, state, and review decision.

## Try the example

Use Dagger 0.21.12 with a local Docker Engine. Download [examples/succeeded.json](examples/succeeded.json) or save an equivalent file from an authorized upstream step. From a directory containing that sample:

```sh
dagger -m github.com/shisan12323/giky-api-dagger-media-review@v0.1.0 call review-task \
  --snapshot ./examples/succeeded.json \
  --expected-task-id 5f08bede-d94c-4b79-8933-43d86a322ce9 decision
```

The sample returns `ready_for_review`. Pass `--human-approved=true` only after a trusted, authorized reviewer approves the same job. Unfinished jobs return `wait`, failed jobs return `blocked`, and jobs in `needs_review` return `manual_check`. A mismatched task ID, invalid data, or a file larger than 256 KiB fails the check.

For a live pipeline, have a trusted upstream job fetch the status using an API key and produce a minimized JSON snapshot containing only `id` and `status`. See the [Giky API documentation](https://gikyapi.com/docs/). The Dagger module requires no Giky key, performs no status requests, and does not create a generation job. Any API or credit use belongs to the upstream process.

The [native verification](https://github.com/shisan12323/giky-api-claude-code/actions/runs/47603571208) exercised eight synthetic checks on a local Docker-backed Dagger engine.
