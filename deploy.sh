#!/usr/bin/env bash
# 推送站点到 GitHub 并开启 GitHub Pages（main 分支根目录）
# 用法：GITHUB_TOKEN=ghp_xxx bash deploy.sh
set -euo pipefail
cd "$(dirname "$0")"

: "${GITHUB_TOKEN:?请先设置 GITHUB_TOKEN（需要 repo 写权限）}"

REPO="xianyu110/tryallapi-hub"

echo "创建 GitHub 仓库（如已存在会自动跳过）..."
curl -s -o /dev/null -X POST \
  -H "Authorization: Bearer ${GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/user/repos \
  -d '{"name":"tryallapi-hub","description":"TryAllAPI 全模型实测汇总：278 个在架模型 + 逐模型介绍 + 真实操作截图","homepage":"https://xianyu110.github.io/tryallapi-hub/","public":true}' || true

git init -q
git checkout -q -B main
git config user.name "xianyu110"
git config user.email "xianyu110@users.noreply.github.com"
git add -A
git commit -q -m "Add TryAllAPI verified model hub (278 models, live screenshots)"
git remote remove origin 2>/dev/null || true
git remote add origin "https://xianyu110:${GITHUB_TOKEN}@github.com/${REPO}.git"
git push -q -u --force origin main
git remote set-url origin "https://github.com/${REPO}.git"

echo "开启 GitHub Pages..."
curl -s -X PUT \
  -H "Authorization: Bearer ${GITHUB_TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/${REPO}/pages \
  -d '{"source":{"branch":"main","path":"/"}}' | python -c "import sys,json; d=json.load(sys.stdin); print('Pages:', d.get('html_url') or d.get('message'))"

echo "完成：https://xianyu110.github.io/tryallapi-hub/"
