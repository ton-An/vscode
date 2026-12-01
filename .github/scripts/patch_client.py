p = 'src/vs/platform/agentHost/node/sshRemoteAgentHostHelpers.ts'
s = open(p).read()
s = s.replace(
    "const base = 'https://update.code.visualstudio.com';",
    "const base = 'https://github.com/ton-An/vscode/releases/download';")
s = s.replace(
    "return `${base}/commit:${c}/${artifact}/${quality}`;",
    "return `${base}/cli-${c}/${artifact}-${quality}.tar.gz`;")
s = s.replace(
    "return `${base}/latest/${artifact}/${quality}`;",
    "return `${base}/cli-latest/${artifact}-${quality}.tar.gz`;")
assert 'releases/download' in s and 'cli-${c}' in s, 'client patch failed'
open(p, 'w').write(s)
