// Starts the `feed` workflow every 15 minutes. GitHub's own schedule is best effort and skipped
// most runs (4 in two days), so the feed went stale; Cloudflare's cron triggers keep time.
// Secret GITHUB_TOKEN: a fine-grained token limited to this repository, Actions read and write.

const WORKFLOW = "https://api.github.com/repos/atchoupitchou/ralenti/actions/workflows/feed.yml/dispatches";

export default {
  async scheduled(event, env, ctx) {
    const res = await fetch(WORKFLOW, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.GITHUB_TOKEN}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ralenti-feed-trigger",
      },
      body: JSON.stringify({ ref: "main" }),
    });
    // 204 when started. Anything else is thrown, so it shows as a failure in the Worker's logs.
    if (res.status !== 204) throw new Error(`GitHub answered ${res.status}: ${await res.text()}`);
  },
};
