import re

p = 'cli/src/update_service.rs'
s = open(p).read()

# 1. endpoint falls back to a dummy base instead of erroring
a = '.ok_or(CodeError::UpdatesNotConfigured("no service url"))'
assert a in s, 'endpoint pattern not found'
s = s.replace(a, a + '\n        .or_else(|_| Ok(String::from("https://github.com")))', 1)

# 2. latest server commit = the commit this CLI was built from
pat = r'(pub async fn get_latest_commit\([^)]*\)\s*->\s*Result<Release, AnyError>\s*\{)'
assert re.search(pat, s), 'get_latest_commit pattern not found'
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

# 3. download from the fork's release
pat = (r'let download_url = format!\(\s*"\{\}/commit:\{\}/\{\}/\{\}",\s*update_endpoint,\s*'
       r'release\.commit,\s*download_segment,\s*quality_download_segment\(release\.quality\),\s*\);')
assert re.search(pat, s), 'download_url pattern not found'
repl = '''let _ = &update_endpoint;
        let download_url = format!(
            "https://github.com/ton-An/vscode/releases/download/server-{}/{}.tar.gz",
            release.commit, download_segment,
        );'''
s = re.sub(pat, lambda m: repl, s, count=1)

open(p, 'w').write(s)
