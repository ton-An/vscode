import re

p = 'cli/src/update_service.rs'
s = open(p).read()


def fail(msg):
    m = re.search(r'pub async fn get_download_stream.*?\n    \}\n', s, re.S)
    print('--- get_download_stream as found in CI ---')
    print(m.group(0) if m else s[:3000])
    raise SystemExit(msg)


# 1. endpoint falls back to a dummy base instead of erroring
a = '.ok_or(CodeError::UpdatesNotConfigured("no service url"))'
if a not in s:
    fail('endpoint pattern not found')
s = s.replace(a, a + '\n        .or_else(|_| Ok(String::from("https://github.com")))', 1)

# 2. latest server commit = the commit this CLI was built from
pat = r'(pub async fn get_latest_commit\([^)]*\)\s*->\s*Result<Release, AnyError>\s*\{)'
if not re.search(pat, s):
    fail('get_latest_commit pattern not found')
inject = '''
        if matches!(target, TargetKind::Server) {
            if let Some(c) = crate::constants::VSCODE_CLI_COMMIT {
                return Ok(Release {
                    target,
                    platform,
                    quality,
                    name: String::from("pr-build"),
                    commit: c.to_string(),
                });
            }
        }'''
s = re.sub(pat, lambda m: m.group(1) + inject, s, count=1)

# 3. download from the fork's release (loose match: the format! call that uses "/commit:")
pat = r'let download_url = format!\(\s*"[^"]*commit:[^"]*"[^;]*?\);'
if not re.search(pat, s, re.S):
    fail('download_url pattern not found')
repl = '''let _ = &update_endpoint;
        let download_url = format!(
            "https://github.com/ton-An/vscode/releases/download/server-{}/{}.tar.gz",
            release.commit, download_segment,
        );'''
s = re.sub(pat, lambda m: repl, s, count=1, flags=re.S)

# the replacement relies on these names existing in get_download_stream
assert 'release.commit' in repl and 'download_segment' in s

open(p, 'w').write(s)
print('patched', p)
