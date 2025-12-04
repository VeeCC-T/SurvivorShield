# Branch Protection Rules Configuration

This document provides instructions for configuring branch protection rules for the SurvivorShield backend repository to ensure code quality and security.

## Overview

Branch protection rules enforce quality standards by requiring tests to pass and code reviews before merging changes to the main branch.

## Configuration Steps

### 1. Access Branch Protection Settings

1. Navigate to your GitHub repository
2. Click on **Settings** tab
3. In the left sidebar, click **Branches**
4. Under "Branch protection rules", click **Add rule** or **Edit** if a rule already exists

### 2. Configure Protection for `main` Branch

#### Branch Name Pattern
```
main
```

#### Required Settings

**Require a pull request before merging**
- ✅ Enable this option
- **Require approvals**: Set to `1` (at least one code review required)
- ✅ Dismiss stale pull request approvals when new commits are pushed
- ✅ Require review from Code Owners (optional, if you have a CODEOWNERS file)

**Require status checks to pass before merging**
- ✅ Enable this option
- ✅ Require branches to be up to date before merging
- **Required status checks**: Add the following checks:
  - `test` (this is the job name from `.github/workflows/test.yml`)
  - Or more specifically: `test / test` if GitHub shows it that way

**Require conversation resolution before merging**
- ✅ Enable this option (ensures all review comments are addressed)

**Require signed commits** (optional but recommended)
- ⬜ Enable if your team uses GPG signing

**Require linear history** (optional)
- ⬜ Enable to prevent merge commits (enforces rebase or squash)

**Include administrators**
- ✅ Enable to apply rules to repository administrators as well

**Restrict who can push to matching branches** (optional)
- ⬜ Enable if you want to restrict direct pushes to specific users/teams

**Allow force pushes**
- ⬜ Keep disabled (force pushes should not be allowed on main)

**Allow deletions**
- ⬜ Keep disabled (main branch should not be deletable)

### 3. Save Changes

Click **Create** or **Save changes** to apply the branch protection rules.

## Verification

After configuration, verify the rules are working:

1. Create a test branch: `git checkout -b test/branch-protection`
2. Make a small change and commit
3. Push the branch: `git push origin test/branch-protection`
4. Open a pull request to `main`
5. Verify that:
   - The PR cannot be merged until tests pass
   - The PR cannot be merged until it receives at least one approval
   - The "Merge" button is disabled until all requirements are met

## CI/CD Workflow Integration

The branch protection rules work in conjunction with the GitHub Actions workflow defined in `.github/workflows/test.yml`:

- **On Pull Request**: Tests run automatically when a PR is opened or updated
- **On Push to Main**: Tests run after merge to ensure main branch integrity
- **Status Checks**: The `test` job must pass (includes linting and coverage checks)
- **Coverage Requirement**: Tests must achieve at least 70% code coverage

## Troubleshooting

### Tests Not Showing as Required Status Check

If the `test` job doesn't appear in the list of available status checks:

1. Ensure the workflow has run at least once on a pull request
2. Wait a few minutes for GitHub to register the workflow
3. Refresh the branch protection settings page
4. The status check should now appear in the dropdown

### Merge Button Still Enabled Despite Failing Tests

1. Verify the status check name matches exactly (case-sensitive)
2. Ensure "Require status checks to pass before merging" is enabled
3. Check that the specific status check is selected in the list

### Administrators Can Still Merge Without Approval

1. Enable "Include administrators" in the branch protection settings
2. This ensures even repository admins must follow the rules

## Best Practices

1. **Always require code review**: At least one approval helps catch issues
2. **Keep branches up to date**: Prevents integration issues
3. **Resolve all conversations**: Ensures feedback is addressed
4. **Monitor CI/CD failures**: Fix failing tests promptly
5. **Regular rule review**: Periodically review and update protection rules

## Related Documentation

- [GitHub Actions Workflow](.github/workflows/test.yml)
- [Testing Documentation](../backend/tests/README.md)
- [Contributing Guidelines](../CONTRIBUTING.md) (if exists)

## Requirements Validation

This configuration satisfies the following requirements:

- **Requirement 13.3**: Tests run automatically via GitHub Actions on pull requests
- **Requirement 13.4**: Linting checks execute in CI pipeline
- **Requirement 13.5**: Tests must pass before merge, and code review is required

## Support

For issues with branch protection or CI/CD:

1. Check the [GitHub Actions documentation](https://docs.github.com/en/actions)
2. Review the [Branch protection documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/defining-the-mergeability-of-pull-requests/about-protected-branches)
3. Contact the repository maintainers
