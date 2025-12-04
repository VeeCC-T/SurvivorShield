#!/bin/bash

# Setup Branch Protection Rules for SurvivorShield Backend
# This script uses GitHub CLI (gh) to configure branch protection rules
# 
# Prerequisites:
# - GitHub CLI installed (https://cli.github.com/)
# - Authenticated with GitHub: gh auth login
# - Admin access to the repository

set -e

echo "🔒 Setting up branch protection rules for 'main' branch..."

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ GitHub CLI (gh) is not installed."
    echo "Please install it from: https://cli.github.com/"
    echo "Or configure branch protection manually using .github/BRANCH_PROTECTION.md"
    exit 1
fi

# Check if authenticated
if ! gh auth status &> /dev/null; then
    echo "❌ Not authenticated with GitHub CLI."
    echo "Please run: gh auth login"
    exit 1
fi

# Get repository information
REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)
echo "📦 Repository: $REPO"

# Configure branch protection for main
echo "⚙️  Configuring branch protection rules..."

gh api \
  --method PUT \
  -H "Accept: application/vnd.github+json" \
  "/repos/$REPO/branches/main/protection" \
  -f required_status_checks='{"strict":true,"contexts":["test"]}' \
  -f enforce_admins=true \
  -f required_pull_request_reviews='{"dismiss_stale_reviews":true,"require_code_owner_reviews":false,"required_approving_review_count":1}' \
  -f restrictions=null \
  -f required_linear_history=false \
  -f allow_force_pushes=false \
  -f allow_deletions=false \
  -f required_conversation_resolution=true

echo "✅ Branch protection rules configured successfully!"
echo ""
echo "📋 Summary of applied rules:"
echo "  - Require pull request before merging"
echo "  - Require 1 approval"
echo "  - Dismiss stale reviews on new commits"
echo "  - Require status checks to pass (test job)"
echo "  - Require branches to be up to date"
echo "  - Require conversation resolution"
echo "  - Enforce rules for administrators"
echo "  - Prevent force pushes"
echo "  - Prevent branch deletion"
echo ""
echo "🔍 Verify the configuration at:"
echo "   https://github.com/$REPO/settings/branches"
