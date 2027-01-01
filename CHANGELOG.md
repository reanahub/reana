<!-- markdownlint-disable MD013 -->

# Changelog

## [0.95.0](https://github.com/reanahub/reana/compare/0.9.4...0.95.0) (2027-01-01)


### ⚠ BREAKING CHANGES

* **helm:** Upgrade the REANA cluster, UI and clients together for OIDC; legacy access tokens and SSO configuration no longer work. Configure an external HTTPS issuer or enable development Keycloak, and supply the audience, required role and client credentials. Back up the database before applying migrations, which permanently remove legacy tokens, and link existing accounts to issuer subjects before login. Returning to the legacy token schema requires restoring the backup. Use reana-client login after client-setup-environment, which no longer exports a token or accepts --namespace, --instance-name or --insecure-url. Admit notebook images that honour NOTEBOOK_ARGS and rename conflicting user secrets. Keep Keycloak identity storage persistent where it must survive pod replacement, and renew delegated GitLab webhook authorisation.
* **reana-dev:** The `docker-build` command is now intended for single-platform local development builds only, and the `docker-push` command has been fully deprecated in favour of `release-docker`.

### Build

* **helm:** bump Redis cache image from 5.0.5 to 8.6.3 ([#966](https://github.com/reanahub/reana/issues/966)) ([f9416fb](https://github.com/reanahub/reana/commit/f9416fb3534a76ed31608a473387df7c35192277))
* **helm:** require Kubernetes 1.30 or later ([#1062](https://github.com/reanahub/reana/issues/1062)) ([62ee4fb](https://github.com/reanahub/reana/commit/62ee4fb0b02df6b18e3fa23f546a0af8ba6753dc))
* **helm:** update container images of external dependencies ([#1004](https://github.com/reanahub/reana/issues/1004)) ([019a3c6](https://github.com/reanahub/reana/commit/019a3c6becab938f28c753a4c03572ec96e30764)), refs [#766](https://github.com/reanahub/reana/issues/766)
* **helm:** upgrade Dask Kubernetes operator chart to 2026.3.0 ([#1025](https://github.com/reanahub/reana/issues/1025)) ([e8113e8](https://github.com/reanahub/reana/commit/e8113e8241cd1072ca6d4675af30ce29b76a3782))
* **helm:** upgrade Keycloak to 26.8.2 ([#1064](https://github.com/reanahub/reana/issues/1064)) ([6d46241](https://github.com/reanahub/reana/commit/6d46241f457ee09cc48443c2cf255dd6db416ea1))
* **helm:** upgrade PgBouncer to 1.24.1 ([#907](https://github.com/reanahub/reana/issues/907)) ([d449404](https://github.com/reanahub/reana/commit/d449404768de015a0d47da67d7aee4339849ba76))
* **helm:** upgrade PgBouncer to 1.26.1 ([#1064](https://github.com/reanahub/reana/issues/1064)) ([7f5fce0](https://github.com/reanahub/reana/commit/7f5fce0d1e4a2fc3130eede199f45dd007978581))
* **helm:** upgrade PostgreSQL to 18.6 ([#1022](https://github.com/reanahub/reana/issues/1022)) ([79f6e46](https://github.com/reanahub/reana/commit/79f6e46ab901da7761f2f1c353b7ff28f9143426))
* **helm:** upgrade PostgreSQL to 18.7 ([#1064](https://github.com/reanahub/reana/issues/1064)) ([1cc0b79](https://github.com/reanahub/reana/commit/1cc0b79490aa2fff673ca32b9b7c8634ec7bde4e))
* **helm:** upgrade Redis to 8.10.3 ([#1064](https://github.com/reanahub/reana/issues/1064)) ([deb8e15](https://github.com/reanahub/reana/commit/deb8e15a9f3ec3176163366cecd26e3d38546228))
* **helm:** upgrade Traefik chart to 42.4.1 ([#1062](https://github.com/reanahub/reana/issues/1062)) ([532938c](https://github.com/reanahub/reana/commit/532938c9e1cf765378e927d0f99e53b99e028269))
* **python:** declare licence without deprecated classifier ([#1093](https://github.com/reanahub/reana/issues/1093)) ([c2e5156](https://github.com/reanahub/reana/commit/c2e51560ae584aa19e26737c1574b45efc70cdfd)), refs [#1087](https://github.com/reanahub/reana/issues/1087)
* **python:** require Python 3.12 or later ([#1117](https://github.com/reanahub/reana/issues/1117)) ([5aaf05b](https://github.com/reanahub/reana/commit/5aaf05b8f8ff1f8b82638f2a94e4209fe3d32eae))
* **python:** upgrade semver to 3.1.3 or later ([#1079](https://github.com/reanahub/reana/issues/1079)) ([e42482c](https://github.com/reanahub/reana/commit/e42482c7b52420920877068a4d9c448c8dd8ee89))
* **scripts:** prefetch Keycloak, PgBouncer and Traefik images ([#1064](https://github.com/reanahub/reana/issues/1064)) ([888583a](https://github.com/reanahub/reana/commit/888583a035c421d84a4ec71c81c56f707968c34a))


### Features

* **config:** add new reana-demo-lhcb-run2-b2jpsik example ([#928](https://github.com/reanahub/reana/issues/928)) ([c90496a](https://github.com/reanahub/reana/commit/c90496ac5a825e804c99a2db3bde98b1ff1823a7))
* **helm:** add auth.cliLoopbackPort for CLI login callback ([#1040](https://github.com/reanahub/reana/issues/1040)) ([35065eb](https://github.com/reanahub/reana/commit/35065eb17d7f94ed370362439c3683cf502a4040))
* **helm:** add configurable UI security headers ([#945](https://github.com/reanahub/reana/issues/945)) ([9fe2c49](https://github.com/reanahub/reana/commit/9fe2c49b1e6e6d7fc43c5ac4f1d4eaf1ee752263))
* **helm:** add configurable workspace listing limits ([#900](https://github.com/reanahub/reana/issues/900)) ([cdcaa96](https://github.com/reanahub/reana/commit/cdcaa96c957c65fa046fa54447fa6b55e7899b1b))
* **helm:** add controller uWSGI ConfigMaps ([#953](https://github.com/reanahub/reana/issues/953)) ([ecdaffc](https://github.com/reanahub/reana/commit/ecdaffc4e80d437b2e8099d093ffed2d24625a93))
* **helm:** add EOSC SSO authentication option ([#911](https://github.com/reanahub/reana/issues/911)) ([9ad4b4a](https://github.com/reanahub/reana/commit/9ad4b4ad1dfaf6b61df2f029bb7b617594e8da9e))
* **helm:** add k8s resource request/limits for infra components ([#889](https://github.com/reanahub/reana/issues/889)) ([865bd99](https://github.com/reanahub/reana/commit/865bd998547755f1e3e97133639917f30c8ac99f))
* **helm:** add Kueue scheduling option for user workloads ([#903](https://github.com/reanahub/reana/issues/903)) ([02053cf](https://github.com/reanahub/reana/commit/02053cfb10762877fd5dfe236713548334984b20)), refs [#800](https://github.com/reanahub/reana/issues/800)
* **helm:** add new component reana-dask-kubernetes-operator ([#891](https://github.com/reanahub/reana/issues/891)) ([909d2e0](https://github.com/reanahub/reana/commit/909d2e070fbb22e7dd81c562d42108a5760cd63b))
* **helm:** add quota management secret configuration ([#908](https://github.com/reanahub/reana/issues/908)) ([301fc2a](https://github.com/reanahub/reana/commit/301fc2a962a6401eb730ebaace455b7f3f0df9a2))
* **helm:** add quota period Helm support ([#931](https://github.com/reanahub/reana/issues/931)) ([37af266](https://github.com/reanahub/reana/commit/37af266f60ad2fd11cdc7a7add4417313b9e1f57))
* **helm:** add read-only root filesystem option for user pods ([#1041](https://github.com/reanahub/reana/issues/1041)) ([c97ca55](https://github.com/reanahub/reana/commit/c97ca55c852db75e41d0d09d61fe2ce2a86fe992)), refs [#1042](https://github.com/reanahub/reana/issues/1042)
* **helm:** add token management secret configuration ([#950](https://github.com/reanahub/reana/issues/950)) ([fe71ab3](https://github.com/reanahub/reana/commit/fe71ab361986f3e215e1bf0509886e4e0ce8f8c9))
* **helm:** add value to customise vetted container images ([#902](https://github.com/reanahub/reana/issues/902)) ([207b10f](https://github.com/reanahub/reana/commit/207b10f9aba3064a8ca546bf36e119f2e9fc8ef6))
* **helm:** add values to set backend-specific concurrency limits ([#972](https://github.com/reanahub/reana/issues/972)) ([8a1ec1d](https://github.com/reanahub/reana/commit/8a1ec1d64bfda0e87fd1162dda6bd14e9408c808))
* **helm:** allow automatic access token issuance ([#927](https://github.com/reanahub/reana/issues/927)) ([4d85bc1](https://github.com/reanahub/reana/commit/4d85bc10b679044a181e960aa0a40a8a8bd35549)), refs [#925](https://github.com/reanahub/reana/issues/925)
* **helm:** allow configuring number of threads for Dask workers ([#877](https://github.com/reanahub/reana/issues/877)) ([3e3dc24](https://github.com/reanahub/reana/commit/3e3dc24646f94f6b4ba83346e979938c83e1a0fe)), refs [#874](https://github.com/reanahub/reana/issues/874)
* **helm:** allow custom session lifetime ([#937](https://github.com/reanahub/reana/issues/937)) ([2ea8abf](https://github.com/reanahub/reana/commit/2ea8abf4cd1e56b97ffe7ba62daa06a344ea20d4))
* **helm:** allow customising minimum Kubernetes job user ID ([#956](https://github.com/reanahub/reana/issues/956)) ([1cd83ab](https://github.com/reanahub/reana/commit/1cd83abcbbc76cecca8b33e6bdb53a8c3a7985b1))
* **helm:** allow only reana-server to connect to reana-cache ([#847](https://github.com/reanahub/reana/issues/847)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **helm:** collect logs from Dask pods ([#850](https://github.com/reanahub/reana/issues/850)) ([06fa887](https://github.com/reanahub/reana/commit/06fa887e1e8aa3c99058ae4c5a6c6491337cefa2))
* **helm:** deploy OIDC authentication and bundled Keycloak ([#976](https://github.com/reanahub/reana/issues/976)) ([0a4f306](https://github.com/reanahub/reana/commit/0a4f306ce1ed459c5e78dbf5f95685d4b564bd4d))
* **helm:** enrich disabled local development configuration ([#983](https://github.com/reanahub/reana/issues/983)) ([798a5ca](https://github.com/reanahub/reana/commit/798a5caba211fe68052ac280c37c251295721d22))
* **helm:** increase default rate limit to 40 requests per second ([#890](https://github.com/reanahub/reana/issues/890)) ([3375dae](https://github.com/reanahub/reana/commit/3375daed3b428bcc0c692dfdaa4ee828eb8f726c))
* **helm:** increase default rate limit to 40 requests per second ([#890](https://github.com/reanahub/reana/issues/890)) ([e377407](https://github.com/reanahub/reana/commit/e377407a85329d2b609900bd8457b1d92eee7299))
* **helm:** introduce `node_label_infrastructurewc` Helm value ([#885](https://github.com/reanahub/reana/issues/885)) ([3375dae](https://github.com/reanahub/reana/commit/3375daed3b428bcc0c692dfdaa4ee828eb8f726c))
* **helm:** introduce `node_label_infrastructurewc` Helm value ([#885](https://github.com/reanahub/reana/issues/885)) ([4aac8f4](https://github.com/reanahub/reana/commit/4aac8f49419ba452679cd48cd5027c3597c94df5))
* **helm:** introduce `traefik.external` Helm chart value ([#866](https://github.com/reanahub/reana/issues/866)) ([b2074bc](https://github.com/reanahub/reana/commit/b2074bc7b261ec7aa7eefc40590b6dd94905cc8c)), refs [#852](https://github.com/reanahub/reana/issues/852)
* **helm:** introduce resource requests and limits for job pods ([#888](https://github.com/reanahub/reana/issues/888)) ([3375dae](https://github.com/reanahub/reana/commit/3375daed3b428bcc0c692dfdaa4ee828eb8f726c))
* **helm:** introduce resource requests and limits for job pods ([#888](https://github.com/reanahub/reana/issues/888)) ([15ca171](https://github.com/reanahub/reana/commit/15ca1719594830a90f45002208e050b3c9f99102)), refs [#883](https://github.com/reanahub/reana/issues/883)
* **helm:** keep workflow, user and job labels in OpenSearch ([#1115](https://github.com/reanahub/reana/issues/1115)) ([b4152d6](https://github.com/reanahub/reana/commit/b4152d624a1d8c493d4448f161ce9ae3e0078852))
* **helm:** pass component prefix and namespace to Dask operator ([#1115](https://github.com/reanahub/reana/issues/1115)) ([6eea0c3](https://github.com/reanahub/reana/commit/6eea0c3427955d2e57ed1724fe8fe10deedc5793))
* **helm:** pass vetted image policy to job controllers ([#970](https://github.com/reanahub/reana/issues/970)) ([c31f587](https://github.com/reanahub/reana/commit/c31f5870c4a0928cd5e19772b1119cdcabe73fe2))
* **helm:** release check on most-supported Kubernetes version ([#848](https://github.com/reanahub/reana/issues/848)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **helm:** remove default GitLab host ([#938](https://github.com/reanahub/reana/issues/938)) ([eac01cb](https://github.com/reanahub/reana/commit/eac01cb0e277079431442849a7b6839c91f6f728))
* **helm:** replace FLASK_ENV with FLASK_DEBUG for debug mode ([#946](https://github.com/reanahub/reana/issues/946)) ([83df5a9](https://github.com/reanahub/reana/commit/83df5a97ef01320a49c3cbf6db5747cfff7843fa))
* **helm:** roll all affected deployments when secrets change ([#923](https://github.com/reanahub/reana/issues/923)) ([048bb40](https://github.com/reanahub/reana/commit/048bb4054f847cf1031dfba423ad578f8d1bed20))
* **helm:** support fsGroup-based shared storage access ([#984](https://github.com/reanahub/reana/issues/984)) ([df18220](https://github.com/reanahub/reana/commit/df182201cc578db8773e5cb2a8f7733278dbd9bb))
* **helm:** support password-protected rabbitmq ([#847](https://github.com/reanahub/reana/issues/847)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **helm:** support password-protected redis ([#847](https://github.com/reanahub/reana/issues/847)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **helm:** support sandboxed workflow specification validation ([#980](https://github.com/reanahub/reana/issues/980)) ([7042200](https://github.com/reanahub/reana/commit/7042200d5381d09d5672d0a837edbb97362adc1e))
* **helm:** support separate runtime namespace for workflow pods ([#955](https://github.com/reanahub/reana/issues/955)) ([2d46c83](https://github.com/reanahub/reana/commit/2d46c83922b289f313ec7b9e8ab600551a60d9db)), refs [#954](https://github.com/reanahub/reana/issues/954)
* **helm:** use a named ACL user for the Redis cache ([#966](https://github.com/reanahub/reana/issues/966)) ([e236d66](https://github.com/reanahub/reana/commit/e236d6617500714e541c925d9f903983fad65167))
* **reana-dev:** add --issue option to git-checkout-pr ([#948](https://github.com/reanahub/reana/issues/948)) ([7d82ed6](https://github.com/reanahub/reana/commit/7d82ed608a12e6b463935de1270cd7242c7ecd4c))
* **reana-dev:** add `--namespace` option to `run-ci` command ([#862](https://github.com/reanahub/reana/issues/862)) ([51c3a11](https://github.com/reanahub/reana/commit/51c3a112c0afd1adeb6f004e986369990630ff5f))
* **reana-dev:** add create-branch option to git-upgrade command ([#958](https://github.com/reanahub/reana/issues/958)) ([d08cb5c](https://github.com/reanahub/reana/commit/d08cb5cb5e6fc4c04bc71e14375df7cdfdc61d19))
* **reana-dev:** add exclude option to helm-upgrade-components ([#1024](https://github.com/reanahub/reana/issues/1024)) ([bee62c7](https://github.com/reanahub/reana/commit/bee62c78150c5e1a25c51e7ef606820a66b7c25e))
* **reana-dev:** add git-iteration-rollover command ([#960](https://github.com/reanahub/reana/issues/960)) ([bc7654e](https://github.com/reanahub/reana/commit/bc7654e5a30248730478152c5d022af5a8f9647b))
* **reana-dev:** add Go client installation and selection ([#1002](https://github.com/reanahub/reana/issues/1002)) ([37a0fee](https://github.com/reanahub/reana/commit/37a0feee188e8cbb632322f7d184f3f8c0c497bc)), refs [#1001](https://github.com/reanahub/reana/issues/1001)
* **reana-dev:** add reana-client-go to git-aggregate-changelog ([#1026](https://github.com/reanahub/reana/issues/1026)) ([222d57a](https://github.com/reanahub/reana/commit/222d57a2a665fbb4bbdd1164d78332097bcff9bc))
* **reana-dev:** add release-docker-copy command ([#919](https://github.com/reanahub/reana/issues/919)) ([219e202](https://github.com/reanahub/reana/commit/219e202790843d378c0d5fc92c64e79b19de8a0f))
* **reana-dev:** add support for pyproject.toml components ([#916](https://github.com/reanahub/reana/issues/916)) ([d475e29](https://github.com/reanahub/reana/commit/d475e29df333001d70f384d8fb381093547da077))
* **reana-dev:** adopt saved client connection settings ([#1013](https://github.com/reanahub/reana/issues/1013)) ([1377c63](https://github.com/reanahub/reana/commit/1377c637d583ee271747127a63d2d26df3a64abc))
* **reana-dev:** allow using Colima/K3s as an alternative to Kind ([#894](https://github.com/reanahub/reana/issues/894)) ([3375dae](https://github.com/reanahub/reana/commit/3375daed3b428bcc0c692dfdaa4ee828eb8f726c))
* **reana-dev:** allow using Colima/K3s as an alternative to Kind ([#894](https://github.com/reanahub/reana/issues/894)) ([ad4cd09](https://github.com/reanahub/reana/commit/ad4cd09078b4f32907d1f22a1a7c86e013f96cde))
* **reana-dev:** auto-create multi-arch release-docker builder ([#959](https://github.com/reanahub/reana/issues/959)) ([aa9f5e5](https://github.com/reanahub/reana/commit/aa9f5e57217f0e0443a3a0b511c3b04b9d1d2b1f))
* **reana-dev:** avoid shell interpolation in git-upgrade command ([#958](https://github.com/reanahub/reana/issues/958)) ([39b3140](https://github.com/reanahub/reana/commit/39b31401d485b433c0403fe0ceeb3ed22cc1ffec))
* **reana-dev:** enhance changelog aggregator for alpha releases ([#921](https://github.com/reanahub/reana/issues/921)) ([73027e0](https://github.com/reanahub/reana/commit/73027e03475211b3b9d15d76e0bacea01a2cac7e))
* **reana-dev:** publish wheels in release-pypi ([#1089](https://github.com/reanahub/reana/issues/1089)) ([ffdaa7c](https://github.com/reanahub/reana/commit/ffdaa7c50b92773eaf1d2510ea629fcbc8a226dd)), refs [#1088](https://github.com/reanahub/reana/issues/1088)
* **reana-dev:** register reana-datastore-s3fs component ([#979](https://github.com/reanahub/reana/issues/979)) ([ca70738](https://github.com/reanahub/reana/commit/ca707381272c0294d629def3b0e451e08c7bd063))
* **reana-dev:** reuse existing local branch in git-checkout-pr ([#947](https://github.com/reanahub/reana/issues/947)) ([6296b66](https://github.com/reanahub/reana/commit/6296b6628cc664e5db0d77d2e9581a66bcb76a50))
* **reana-dev:** support concurrent work in independent srcdirs ([#993](https://github.com/reanahub/reana/issues/993)) ([a1725d0](https://github.com/reanahub/reana/commit/a1725d09b9319e0bd007c3e237d437bd4536577d))
* **reana-dev:** update Dockerfile image.created label on release ([#917](https://github.com/reanahub/reana/issues/917)) ([57ab98f](https://github.com/reanahub/reana/commit/57ab98f9fb0e64e2c3a81bbf08cb10e957f6028f))
* **reana-dev:** use clear headings and highlight errors ([#1100](https://github.com/reanahub/reana/issues/1100)) ([e4ccffc](https://github.com/reanahub/reana/commit/e4ccffc47687901ad06b55af241683d4cb0b02dd))
* **reana-dev:** use Docker Buildx for multi-arch image releases ([#915](https://github.com/reanahub/reana/issues/915)) ([2e59c41](https://github.com/reanahub/reana/commit/2e59c41f9e610bdefe500fa4280799c05bc3db84))
* **scripts:** add local CERN CoreDNS helper ([#989](https://github.com/reanahub/reana/issues/989)) ([6e700b4](https://github.com/reanahub/reana/commit/6e700b4a299e7052ced6852938b374d8a193f80b))
* **scripts:** upgrade Kueue to v0.17.0 ([#940](https://github.com/reanahub/reana/issues/940)) ([4f2ba90](https://github.com/reanahub/reana/commit/4f2ba905773815d5172376d11347f5f97361f673))
* **scripts:** upgrade to Jupyter SciPy 7.2.2 notebook ([#846](https://github.com/reanahub/reana/issues/846)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **scripts:** use clear headings and highlight errors ([#1100](https://github.com/reanahub/reana/issues/1100)) ([16796b0](https://github.com/reanahub/reana/commit/16796b0e4eab75539f5bbb0fcae2663b36b885aa))


### Bug fixes

* **config:** use glob for egg-info in flake8 exclude ([#896](https://github.com/reanahub/reana/issues/896)) ([bee69e4](https://github.com/reanahub/reana/commit/bee69e47090e9746a8c071d95a1dfa62485a1141)), refs [#882](https://github.com/reanahub/reana/issues/882)
* **helm:** add disabling of GitLab host via empty string ([#922](https://github.com/reanahub/reana/issues/922)) ([b182726](https://github.com/reanahub/reana/commit/b1827260c6f9aa71d968862d0a046d9574e8b246))
* **helm:** add quota management secret default ([#982](https://github.com/reanahub/reana/issues/982)) ([50d6cd2](https://github.com/reanahub/reana/commit/50d6cd2bdaac4550841917c673f7c26c699d7e77))
* **helm:** allow interactive-session-cleanup job to access RWC ([#853](https://github.com/reanahub/reana/issues/853)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **helm:** apply quotas and retention to additional workspaces ([#1124](https://github.com/reanahub/reana/issues/1124)) ([5e16597](https://github.com/reanahub/reana/commit/5e16597345b520d4dabf37c8bd03bd5fe43352a6))
* **helm:** apply the database connection settings ([#1098](https://github.com/reanahub/reana/issues/1098)) ([8eee30a](https://github.com/reanahub/reana/commit/8eee30a2ea479e75ba3185cb3add56dbebda96d0))
* **helm:** collect runtime logs for custom component prefixes ([#1115](https://github.com/reanahub/reana/issues/1115)) ([ee44dbe](https://github.com/reanahub/reana/commit/ee44dbe27f59d5c51189a4355bfe9daa3aa97dc4))
* **helm:** derive bundled Keycloak URL from REANA host name ([#1034](https://github.com/reanahub/reana/issues/1034)) ([b1f396f](https://github.com/reanahub/reana/commit/b1f396ff149c7913c884adb9e58411213b8eb1be)), refs [#1032](https://github.com/reanahub/reana/issues/1032)
* **helm:** harmonise REANA host name and port configurations ([#867](https://github.com/reanahub/reana/issues/867)) ([8acfb28](https://github.com/reanahub/reana/commit/8acfb287b916602f8f8f1cedf5d112b545c17300)), refs [#865](https://github.com/reanahub/reana/issues/865)
* **helm:** hide the Nginx version in web UI responses ([#1082](https://github.com/reanahub/reana/issues/1082)) ([14ace5f](https://github.com/reanahub/reana/commit/14ace5f938d393bc8d1b210c3a335bdb8fbdb8f6))
* **helm:** limit workload permissions to configured namespaces ([#1122](https://github.com/reanahub/reana/issues/1122)) ([19761c6](https://github.com/reanahub/reana/commit/19761c633428d4a8f2399d94ada2738a1e38fdcd))
* **helm:** only mount CERN/EOSC SSO secrets when configured ([#966](https://github.com/reanahub/reana/issues/966)) ([1456eb6](https://github.com/reanahub/reana/commit/1456eb60f51eff1d75f5577f5f7359e6f0dee81d))
* **helm:** only mount GitLab OAuth secrets when configured ([#966](https://github.com/reanahub/reana/issues/966)) ([2b4658c](https://github.com/reanahub/reana/commit/2b4658c11bedc79a642c3a1f1fa547e29cd3c51b))
* **helm:** preserve role mappings on bundled Keycloak upgrade ([#1037](https://github.com/reanahub/reana/issues/1037)) ([3a67688](https://github.com/reanahub/reana/commit/3a67688fdcea60968ff831b437c55970a85a89c4)), refs [#1031](https://github.com/reanahub/reana/issues/1031)
* **helm:** quote Helm template values consistently ([#939](https://github.com/reanahub/reana/issues/939)) ([32f3d8f](https://github.com/reanahub/reana/commit/32f3d8f95e0099eb1dc5c5b9b1ae6972b4af5f96))
* **helm:** relax default rate limit for running workflows ([#1077](https://github.com/reanahub/reana/issues/1077)) ([a0655be](https://github.com/reanahub/reana/commit/a0655bed43e17fbecdbe308a490aa7976184f64b)), refs [#1076](https://github.com/reanahub/reana/issues/1076)
* **helm:** remove null default for quota update policy ([#941](https://github.com/reanahub/reana/issues/941)) ([307584d](https://github.com/reanahub/reana/commit/307584dfb329a3b579610dbcd8523bbecec3f560))
* **helm:** remove unused permissions from runtime role ([#1121](https://github.com/reanahub/reana/issues/1121)) ([be6e57f](https://github.com/reanahub/reana/commit/be6e57f9f66e75381b427ec5e772ecd373c15ee8))
* **helm:** require explicit DB, MQ, cache and OpenSearch secrets ([#966](https://github.com/reanahub/reana/issues/966)) ([bc9303f](https://github.com/reanahub/reana/commit/bc9303f1f5bfee138b94fb9322e3441bb51ed31a))
* **helm:** require explicit REANA_SECRET_KEY ([#966](https://github.com/reanahub/reana/issues/966)) ([b2eeacc](https://github.com/reanahub/reana/commit/b2eeaccd4fbda34708752b176937a35b2ab2300b))
* **helm:** respect Traefik settings during Dask cleanup ([#1123](https://github.com/reanahub/reana/issues/1123)) ([8643994](https://github.com/reanahub/reana/commit/8643994b969b523d9d47af3d825419e551d0c655))
* **helm:** serve the sandboxed ROOT viewer of REANA-UI ([#1020](https://github.com/reanahub/reana/issues/1020)) ([f6c279f](https://github.com/reanahub/reana/commit/f6c279f2468dafbe9b545bc9a3482f6c1a1355a0))
* **helm:** stop job controller losing jobs in long workflows ([#1084](https://github.com/reanahub/reana/issues/1084)) ([d651380](https://github.com/reanahub/reana/commit/d651380dbfeaa41d38d96ffe22aa6383bd031958)), refs [#1083](https://github.com/reanahub/reana/issues/1083)
* **helm:** stop PostgreSQL before starting its new version ([#1064](https://github.com/reanahub/reana/issues/1064)) ([7a0c53f](https://github.com/reanahub/reana/commit/7a0c53f6eb2bbe6d2c7c7f856c65e2aa505b6163))
* **helm:** update Traefik chart repository ([#992](https://github.com/reanahub/reana/issues/992)) ([c275bf2](https://github.com/reanahub/reana/commit/c275bf2c254865dc69d9fdaccc94ceb1d90efd8b)), refs [#991](https://github.com/reanahub/reana/issues/991)
* **helm:** use alpha image tag for dask operator ([#942](https://github.com/reanahub/reana/issues/942)) ([10702a9](https://github.com/reanahub/reana/commit/10702a9ded4091dcbd9195e04cac8b4f4a17cf79))
* **helm:** use dedicated service account for Dask operator ([#1122](https://github.com/reanahub/reana/issues/1122)) ([206e8c0](https://github.com/reanahub/reana/commit/206e8c0e2d2f4b94766ca437ed58c4cd74543734))
* **helm:** use explicit uWSGI socket files ([#1120](https://github.com/reanahub/reana/issues/1120)) ([5ff7775](https://github.com/reanahub/reana/commit/5ff77750d557fa5c6c0efd9d668fa9c17110df41))
* **helm:** use int64 for large numeric template values ([#941](https://github.com/reanahub/reana/issues/941)) ([c817d7a](https://github.com/reanahub/reana/commit/c817d7ae60f452e4a09702a1c28e721828adac1d))
* **reana-dev:** activate environment using dot-source command ([#965](https://github.com/reanahub/reana/issues/965)) ([08739a9](https://github.com/reanahub/reana/commit/08739a90a512de9b84063ee8afaaa2317402a01d)), refs [#962](https://github.com/reanahub/reana/issues/962)
* **reana-dev:** avoid multi-manifest indices in kind load ([#961](https://github.com/reanahub/reana/issues/961)) ([8eaf55d](https://github.com/reanahub/reana/commit/8eaf55d4e7ed597762c8807eed1f5a4ad7709fc7))
* **reana-dev:** bump split image tags in helm-upgrade-components ([#1025](https://github.com/reanahub/reana/issues/1025)) ([c41cb7f](https://github.com/reanahub/reana/commit/c41cb7f63f3dbef8d7ea969a2c7c6ecbf5d5a344))
* **reana-dev:** correctly handle missing changelog of components ([#858](https://github.com/reanahub/reana/issues/858)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **reana-dev:** create Go component tags in git-tag ([#1016](https://github.com/reanahub/reana/issues/1016)) ([9609712](https://github.com/reanahub/reana/commit/96097126af4ede4614ff93fea6625ebb4db4cc5b))
* **reana-dev:** detect versions in git-create-release-commit ([#936](https://github.com/reanahub/reana/issues/936)) ([0243ef7](https://github.com/reanahub/reana/commit/0243ef72afb2d532b388d424f2678c520a790179))
* **reana-dev:** enable `run-example` fallback legacy checks ([#928](https://github.com/reanahub/reana/issues/928)) ([90f1467](https://github.com/reanahub/reana/commit/90f1467f7e31d1d28f408f5d7dbc9ce581069337))
* **reana-dev:** gracefully skip unknown pull-request components ([#1101](https://github.com/reanahub/reana/issues/1101)) ([88a611c](https://github.com/reanahub/reana/commit/88a611ce71dc6955d1395fbbb71675770352b97b))
* **reana-dev:** handle multi-match in git-upgrade-shared-modules ([#936](https://github.com/reanahub/reana/issues/936)) ([bc946d5](https://github.com/reanahub/reana/commit/bc946d5c6c2e37b9aba29da12ec02726d47f5f8d))
* **reana-dev:** improve component detection from subdirectories ([#910](https://github.com/reanahub/reana/issues/910)) ([471e5a3](https://github.com/reanahub/reana/commit/471e5a3b6278302a7a2c9d03ff6a512448d66dda))
* **reana-dev:** install all client components in one pip call ([#946](https://github.com/reanahub/reana/issues/946)) ([25e4593](https://github.com/reanahub/reana/commit/25e4593006bb7fefe5519f23f97c966efd334eba))
* **reana-dev:** keep image digests equal in release-docker-copy ([#1092](https://github.com/reanahub/reana/issues/1092)) ([471f182](https://github.com/reanahub/reana/commit/471f182b4d1e69c01da226158cfc9ba845ed5365))
* **reana-dev:** list reana-db among cluster components only ([#1117](https://github.com/reanahub/reana/issues/1117)) ([831dbf2](https://github.com/reanahub/reana/commit/831dbf22e9c8ef8ea24e4e259533a23cf670b610))
* **reana-dev:** make /var/reana group-writable in cluster-deploy ([#1018](https://github.com/reanahub/reana/issues/1018)) ([3ebc1b0](https://github.com/reanahub/reana/commit/3ebc1b016b2f102364d3f9b11b69aad7ad6bf644))
* **reana-dev:** scope git-upgrade-shared-modules file lookup ([#1019](https://github.com/reanahub/reana/issues/1019)) ([a9dab25](https://github.com/reanahub/reana/commit/a9dab25b7e018c1ce7986054ecadde6d11094b8a))
* **reana-dev:** show run-example verdicts under the test matrix ([#1112](https://github.com/reanahub/reana/issues/1112)) ([b77ac86](https://github.com/reanahub/reana/commit/b77ac861a1e868776ff86d4af5946043ce6ed170))
* **reana-dev:** strip `--no-index` in `git-upgrade-requirements` ([#1017](https://github.com/reanahub/reana/issues/1017)) ([465184a](https://github.com/reanahub/reana/commit/465184a34915d0fd00818603f75b01e526b71b93))
* **reana-dev:** upgrade shared modules in both setup/pyproject ([#934](https://github.com/reanahub/reana/issues/934)) ([d3ac466](https://github.com/reanahub/reana/commit/d3ac4663802d3abfa3cf50cc96641c616e56703c))
* **reana-dev:** use chore commit scope when bumping dependencies ([#868](https://github.com/reanahub/reana/issues/868)) ([3788789](https://github.com/reanahub/reana/commit/378878948e1fa99e3f2e336cbf5d699753aaa08d))
* **reana-dev:** use correct `--python-tests` flag in tests ([#946](https://github.com/reanahub/reana/issues/946)) ([01a44b9](https://github.com/reanahub/reana/commit/01a44b9b5872531576071a5a77556f66097329f4))
* **reana-dev:** use current PR references in git-checkout-pr ([#988](https://github.com/reanahub/reana/issues/988)) ([e1d4a62](https://github.com/reanahub/reana/commit/e1d4a6246080b3f9c7bc4ed58413079c465da917)), refs [#987](https://github.com/reanahub/reana/issues/987)
* **reana-dev:** use PEP440 version format for reana-client tags ([#920](https://github.com/reanahub/reana/issues/920)) ([17fd87d](https://github.com/reanahub/reana/commit/17fd87d0be04bd27fd65273b14cc5d2639b014d7))
* **reana-dev:** wait for pods in cluster-undeploy before cleanup ([#1023](https://github.com/reanahub/reana/issues/1023)) ([a6e1422](https://github.com/reanahub/reana/commit/a6e1422a0e1a0cf1f2d63eb507312d9422016db3))


### Performance improvements

* **reana-dev:** check local branches with `git show-ref` ([#969](https://github.com/reanahub/reana/issues/969)) ([35cba20](https://github.com/reanahub/reana/commit/35cba20c2a5814337f09f1fbac5b236095a4f406))
* **reana-dev:** drop `shell=True` from remaining hot paths ([#969](https://github.com/reanahub/reana/issues/969)) ([1758677](https://github.com/reanahub/reana/commit/1758677de9f97a0e29bb9f6ca3c127c5d1f8e88c))
* **reana-dev:** run `git-fetch` components in parallel ([#969](https://github.com/reanahub/reana/issues/969)) ([0050b04](https://github.com/reanahub/reana/commit/0050b049a8b9840e1ca47c284d80b73cacb2ccd2))
* **reana-dev:** speed up git-status on macOS ([#969](https://github.com/reanahub/reana/issues/969)) ([5824e15](https://github.com/reanahub/reana/commit/5824e155b98ea03add5350e813a07516759c9485))


### Code refactoring

* **pytest:** drop pytest-reana and use pytest directly ([#949](https://github.com/reanahub/reana/issues/949)) ([5d681f6](https://github.com/reanahub/reana/commit/5d681f6b2df7b6db530a90f259cfc9a52d5db2fe))


### Code style

* **python:** adapt code base to the new black version ([#921](https://github.com/reanahub/reana/issues/921)) ([ccd3077](https://github.com/reanahub/reana/commit/ccd307742be5c8635e36034ec8903208d60b3f7e))


### Continuous integration

* **actions:** upgrade GitHub actions to latest versions ([#1095](https://github.com/reanahub/reana/issues/1095)) ([3ea32c8](https://github.com/reanahub/reana/commit/3ea32c885bc7b468bf4911c3be9444771b7a8b09)), refs [#1091](https://github.com/reanahub/reana/issues/1091)
* **commitlint:** fix local running of commit linter on macOS ([#898](https://github.com/reanahub/reana/issues/898)) ([c48d92a](https://github.com/reanahub/reana/commit/c48d92a4e089f61f27302c16e3657a71146d34d7))
* **helm:** configure target branch name for helm linting ([#863](https://github.com/reanahub/reana/issues/863)) ([e2b6037](https://github.com/reanahub/reana/commit/e2b603726ea37a946d0ec09999645861c9e75ce1))
* **helm:** configure target branch name for helm linting ([#885](https://github.com/reanahub/reana/issues/885)) ([3375dae](https://github.com/reanahub/reana/commit/3375daed3b428bcc0c692dfdaa4ee828eb8f726c))
* **helm:** configure target branch name for helm linting ([#885](https://github.com/reanahub/reana/issues/885)) ([823f9fc](https://github.com/reanahub/reana/commit/823f9fc80a880176dbbc52d6d3622fb3a12ded8e))
* **python:** pin setuptools below 81 ([#926](https://github.com/reanahub/reana/issues/926)) ([75303e4](https://github.com/reanahub/reana/commit/75303e459011f14eae421feb5236ec4a4c597ab8))
* **release-please:** upgrade action to v5 ([#998](https://github.com/reanahub/reana/issues/998)) ([360a686](https://github.com/reanahub/reana/commit/360a686d985938f47cbc4ed32e997a4cfc7a9811))
* **run-tests:** add usage help and refactor options ([#930](https://github.com/reanahub/reana/issues/930)) ([5bb9b8d](https://github.com/reanahub/reana/commit/5bb9b8de446e27de0fcdc89f0fce805a81d01783))
* **run-tests:** use clear headings and highlight errors ([#1100](https://github.com/reanahub/reana/issues/1100)) ([1dbe186](https://github.com/reanahub/reana/commit/1dbe1866ce3329cf6bc1c43372ca9e2df18fbbce))
* **runners:** upgrade CI runners to Ubuntu 22.04 ([#890](https://github.com/reanahub/reana/issues/890)) ([3375dae](https://github.com/reanahub/reana/commit/3375daed3b428bcc0c692dfdaa4ee828eb8f726c))
* **runners:** upgrade CI runners to Ubuntu 22.04 ([#890](https://github.com/reanahub/reana/issues/890)) ([dc0cad7](https://github.com/reanahub/reana/commit/dc0cad72aad4fc668beabc67ba57db7901c5e639))


### Documentation

* **helm:** align README with chart secret hardening ([#966](https://github.com/reanahub/reana/issues/966)) ([2d8c86f](https://github.com/reanahub/reana/commit/2d8c86fc5c483f7c18f8fc2a11dfc95e40e91b51))
* **helm:** clarify secrets-related warning in README ([#847](https://github.com/reanahub/reana/issues/847)) ([d9c375f](https://github.com/reanahub/reana/commit/d9c375fb479829a557f1828a6fcbd30f5a533e26))
* **helm:** describe shared rate-limit counters ([#1052](https://github.com/reanahub/reana/issues/1052)) ([c4ad9a4](https://github.com/reanahub/reana/commit/c4ad9a43c7abb5bec0821057b8e8fa30ce18ceb1))
* **helm:** document all configurable environment variables ([#901](https://github.com/reanahub/reana/issues/901)) ([060c02f](https://github.com/reanahub/reana/commit/060c02f524d52ffd962b953a723a8b3f1946dda0)), refs [#899](https://github.com/reanahub/reana/issues/899)
* **helm:** document browser login rate limit ([#1027](https://github.com/reanahub/reana/issues/1027)) ([90b332c](https://github.com/reanahub/reana/commit/90b332c96389ec091197d93419f1c7efeec5e26b))
* **helm:** document local HTCondor testing ([#989](https://github.com/reanahub/reana/issues/989)) ([5aab9fe](https://github.com/reanahub/reana/commit/5aab9fe70d699cf751defbee97a81a287696d387))
* **helm:** document more environment variables ([#1078](https://github.com/reanahub/reana/issues/1078)) ([2f05fa3](https://github.com/reanahub/reana/commit/2f05fa3cdae506365847fdbe60d7b6435d00dbb7))
* **helm:** document REANA_RATELIMIT_SLOWER and SLOWEST ([#966](https://github.com/reanahub/reana/issues/966)) ([fd6609e](https://github.com/reanahub/reana/commit/fd6609e3e4a301def6bc076e6aea9468a1fe0960))
* **helm:** document the HTCondor job monitoring settings ([#1096](https://github.com/reanahub/reana/issues/1096)) ([25655e0](https://github.com/reanahub/reana/commit/25655e08b281e3796fcfd561b738e4b6d9cc8ec3))
* **helm:** document the setting for missing Slurm jobs ([#1099](https://github.com/reanahub/reana/issues/1099)) ([a305e68](https://github.com/reanahub/reana/commit/a305e689431ad59138b0cac1620237e096f6a9f6))
* **helm:** document the Slurm head node host keys ([#1080](https://github.com/reanahub/reana/issues/1080)) ([859ed97](https://github.com/reanahub/reana/commit/859ed97b819db04365cb41f5e9ef063b5e8ed947))
* **helm:** document the Slurm job monitoring setting ([#1097](https://github.com/reanahub/reana/issues/1097)) ([a257a8d](https://github.com/reanahub/reana/commit/a257a8defe910c0b4be85899493f6784a99cb7ab))
* **helm:** document the workspace download settings ([#1081](https://github.com/reanahub/reana/issues/1081)) ([63ed605](https://github.com/reanahub/reana/commit/63ed6053707cb9c24b041911bf10c724d622009f))
* **helm:** fix outdated image defaults in chart README ([#1025](https://github.com/reanahub/reana/issues/1025)) ([bc7243f](https://github.com/reanahub/reana/commit/bc7243f0a9ec5c9d4d5545a7d45baea14b61b13f))
* **helm:** improve Slurm compute backend documentation ([#985](https://github.com/reanahub/reana/issues/985)) ([371ec22](https://github.com/reanahub/reana/commit/371ec2238a328e6d8743e2b71052d4f1b55bd137))
* **scripts:** use cwl-runner extra for CWL conformance tests ([#1057](https://github.com/reanahub/reana/issues/1057)) ([8f4399b](https://github.com/reanahub/reana/commit/8f4399b53d041293ecdf34851cf5a835cc2c66dc))


### Chores

* **master:** release 0.95.0-alpha.1 ([251a172](https://github.com/reanahub/reana/commit/251a172977e0eb666d4335809ef43ca692fcfeab))

## [0.9.4](https://github.com/reanahub/reana/compare/0.9.3...0.9.4) (2024-12-16)

### :sparkles: What's new in REANA 0.9.4

REANA 0.9.4 is a minor update that adds support for using user secrets in
Jupyter notebook sessions, adds support for the Compute4PUNCH infrastructure,
fixes issues with the HTCondor compute backend job dispatch, and improves the
security of the platform.

Please see the [REANA 0.9.4 release blog
post](https://blog.reana.io/posts/2024/reana-0.9.4) for more information.

### :zap: Detailed changelog for REANA 0.9.4 components

#### reana [0.9.4](https://github.com/reanahub/reana/compare/0.9.3...0.9.4) (2024-12-03)

* [Build] **helm:** add support for Kubernetes 1.30 ([#799](https://github.com/reanahub/reana/issues/799)) ([748ca07](https://github.com/reanahub/reana/commit/748ca0769c24286cb32b8bfaf3df0114748cfae0))
* [Build] **helm:** add support for Kubernetes 1.31 ([#822](https://github.com/reanahub/reana/issues/822)) ([7da51d3](https://github.com/reanahub/reana/commit/7da51d3be56b9bf03381c41342fb141cfb36b84b))
* [Features] **config:** add Compute4PUNCH backend ([#780](https://github.com/reanahub/reana/issues/780)) ([c2f490b](https://github.com/reanahub/reana/commit/c2f490b8251ffcebcf53a72ac5f2bcc9ce0190b4))
* [Features] **helm:** allow cluster administrator to configure ingress host ([#804](https://github.com/reanahub/reana/issues/804)) ([1479730](https://github.com/reanahub/reana/commit/14797309ff964b7897e072801c441c4c34532856))
* [Features] **helm:** allow only reana-server to connect to reana-cache ([#847](https://github.com/reanahub/reana/issues/847)) ([e1772ff](https://github.com/reanahub/reana/commit/e1772ffb39d2b1b4c91893f6eda0301edabb105f))
* [Features] **helm:** release check on most-supported Kubernetes version ([#848](https://github.com/reanahub/reana/issues/848)) ([1a98b0a](https://github.com/reanahub/reana/commit/1a98b0ab4d248544a03d83da13a66b399819f713))
* [Features] **helm:** support password-protected rabbitmq ([#847](https://github.com/reanahub/reana/issues/847)) ([20a0ea8](https://github.com/reanahub/reana/commit/20a0ea8fcf854c74a508f0b415c066a9912fbe34))
* [Features] **helm:** support password-protected redis ([#847](https://github.com/reanahub/reana/issues/847)) ([be12076](https://github.com/reanahub/reana/commit/be1207630b9cb6c694139d458cd3ea545747b95f))
* [Features] **scripts:** upgrade to Jupyter SciPy 7.2.2 notebook ([#846](https://github.com/reanahub/reana/issues/846)) ([1ca9dea](https://github.com/reanahub/reana/commit/1ca9deaf1b73e18774019cf1e0cb5cc1fb1c3016))
* [Bug fixes] **helm:** allow interactive-session-cleanup job to access RWC ([#853](https://github.com/reanahub/reana/issues/853)) ([b9bc602](https://github.com/reanahub/reana/commit/b9bc602fc5be2ab717d2c09cb9018b6e5ca8180e))
* [Bug fixes] **reana-dev:** correctly handle missing changelog of components ([#858](https://github.com/reanahub/reana/issues/858)) ([32549d1](https://github.com/reanahub/reana/commit/32549d1f4f1ce06d6be015721d8abc1598dba5b1)), closes [#857](https://github.com/reanahub/reana/issues/857)
* [Continuous integration] **python:** pin setuptools 70 ([#822](https://github.com/reanahub/reana/issues/822)) ([be45c54](https://github.com/reanahub/reana/commit/be45c549c057ea2356b2f6688dd142c68ea11d44))
* [Documentation] **helm:** clarify secrets-related warning in README ([#847](https://github.com/reanahub/reana/issues/847)) ([fab5591](https://github.com/reanahub/reana/commit/fab559187a49c21d368c4863cd0a888ff831c330))

#### reana-client [0.9.4](https://github.com/reanahub/reana-client/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **docker:** create `reana-client` container image ([#710](https://github.com/reanahub/reana-client/issues/710)) ([2c99c5d](https://github.com/reanahub/reana-client/commit/2c99c5d1bd36e4303885875375085f7d714e8732)), closes [#709](https://github.com/reanahub/reana-client/issues/709)
* [Build] **python:** add support for Python 3.13 ([#736](https://github.com/reanahub/reana-client/issues/736)) ([fd9b944](https://github.com/reanahub/reana-client/commit/fd9b9446d58f21cc6e57b343874d55433532c959))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#736](https://github.com/reanahub/reana-client/issues/736)) ([778df03](https://github.com/reanahub/reana-client/commit/778df037dbeb1340478060e7f913dfff7c0235e5))
* [Continuous integration] **actions:** pin setuptools 70 ([#728](https://github.com/reanahub/reana-client/issues/728)) ([0a4bcc7](https://github.com/reanahub/reana-client/commit/0a4bcc79af33dd00a6a03216be32d10000bb432b))
* [Documentation] **cli:** fix `open` command documentation typo ([#728](https://github.com/reanahub/reana-client/issues/728)) ([c822dd6](https://github.com/reanahub/reana-client/commit/c822dd6570d5474e535be83d0ee4beb44ecee85b))

#### reana-commons [0.9.9](https://github.com/reanahub/reana-commons/compare/0.9.8...0.9.9) (2024-11-28)

* [Build] **python:** add support for Python 3.13 ([#480](https://github.com/reanahub/reana-commons/issues/480)) ([5de7605](https://github.com/reanahub/reana-commons/commit/5de760512a3aa86282a9dc31ac031773ddf49ef6))
* [Features] **schema:** allow Compute4PUNCH backend options ([#445](https://github.com/reanahub/reana-commons/issues/445)) ([0570f4a](https://github.com/reanahub/reana-commons/commit/0570f4ade9135a2d340009d2091c97dfc81a2e60))
* [Bug fixes] **config:** remove hard-coded component host name domain ([#458](https://github.com/reanahub/reana-commons/issues/458)) ([f2faeaa](https://github.com/reanahub/reana-commons/commit/f2faeaa76f42c4484db70766fc1d7a3a122ee38f)), closes [#457](https://github.com/reanahub/reana-commons/issues/457)
* [Continuous integration] **actions:** pin setuptools 70 ([#479](https://github.com/reanahub/reana-commons/issues/479)) ([b80bc70](https://github.com/reanahub/reana-commons/commit/b80bc707fa9311e3e5d00ea71bb17f853845d6bf))

#### reana-db [0.9.5](https://github.com/reanahub/reana-db/compare/0.9.4...0.9.5) (2024-11-26)

* [Features] **cli:** add new `migrate-secret-key` command ([#240](https://github.com/reanahub/reana-db/issues/240)) ([efcbe72](https://github.com/reanahub/reana-db/commit/efcbe724a2797edf94a531a2fd49ae0dc25d29f7))
* [Continuous integration] **actions:** pin setuptools 70 ([#239](https://github.com/reanahub/reana-db/issues/239)) ([3202759](https://github.com/reanahub/reana-db/commit/320275969c64513f695ce59a145088f6222aa594))
* [Continuous integration] **python:** test more Python versions ([#239](https://github.com/reanahub/reana-db/issues/239)) ([e0cba7f](https://github.com/reanahub/reana-db/commit/e0cba7faa97cbf2919c4008ec884ea46ec817cd5))

#### reana-job-controller [0.9.4](https://github.com/reanahub/reana-job-controller/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **deps:** update reana-auth-vomsproxy to 1.3.0 ([#466](https://github.com/reanahub/reana-job-controller/issues/466)) ([72e9ea1](https://github.com/reanahub/reana-job-controller/commit/72e9ea1442d2b6cf7d466d0701e269fda1e15b22))
* [Build] **docker:** pin setuptools 70 ([#465](https://github.com/reanahub/reana-job-controller/issues/465)) ([c593d9b](https://github.com/reanahub/reana-job-controller/commit/c593d9bc84763f142573396be48c762eefa8f6ec))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#477](https://github.com/reanahub/reana-job-controller/issues/477)) ([9cdd06c](https://github.com/reanahub/reana-job-controller/commit/9cdd06c72faa5ded628b2766113ab37ac06f5868))
* [Features] **backends:** add new Compute4PUNCH backend ([#430](https://github.com/reanahub/reana-job-controller/issues/430)) ([4243252](https://github.com/reanahub/reana-job-controller/commit/42432522c8d9dd5e4ee908a16b1be87046908e08))
* [Bug fixes] **config:** read secret key from env ([#476](https://github.com/reanahub/reana-job-controller/issues/476)) ([1b5aa98](https://github.com/reanahub/reana-job-controller/commit/1b5aa98b0ed76ea614dac1209ba23b366d417d9f))
* [Bug fixes] **config:** update reana-auth-vomsproxy to 1.2.1 to fix WLCG IAM ([#457](https://github.com/reanahub/reana-job-controller/issues/457)) ([132868f](https://github.com/reanahub/reana-job-controller/commit/132868f4824a0f4049febf17c90bea0df838e724))
* [Bug fixes] **htcondorcern:** run provided command in unpacked image ([#474](https://github.com/reanahub/reana-job-controller/issues/474)) ([9cda591](https://github.com/reanahub/reana-job-controller/commit/9cda591affaa1f821409961ec4e379e1bf5fa248)), closes [#471](https://github.com/reanahub/reana-job-controller/issues/471)
* [Bug fixes] **htcondorcern:** support multiline commands ([#474](https://github.com/reanahub/reana-job-controller/issues/474)) ([eb07aa9](https://github.com/reanahub/reana-job-controller/commit/eb07aa9b7b03d38dd47cd004ff8b48440ad45c2a)), closes [#470](https://github.com/reanahub/reana-job-controller/issues/470)
* [Bug fixes] **kubernetes:** avoid privilege escalation in Kubernetes jobs ([#476](https://github.com/reanahub/reana-job-controller/issues/476)) ([389f0ea](https://github.com/reanahub/reana-job-controller/commit/389f0ea9606d4ac5fa24458b7cef39e8ab430c64))

#### reana-server [0.9.4](https://github.com/reanahub/reana-server/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#714](https://github.com/reanahub/reana-server/issues/714)) ([94fbf77](https://github.com/reanahub/reana-server/commit/94fbf7766218f4ffaf3f23be64ec6d46be1acb00))
* [Features] **config:** make ACCOUNTS_USERINFO_HEADERS customisable ([#713](https://github.com/reanahub/reana-server/issues/713)) ([8c01d51](https://github.com/reanahub/reana-server/commit/8c01d513c2365f337c26a2211c2ddb82df4186d4))
* [Features] **config:** make APP_DEFAULT_SECURE_HEADERS customisable ([#713](https://github.com/reanahub/reana-server/issues/713)) ([1919358](https://github.com/reanahub/reana-server/commit/1919358cb3b05f09bceff9a904e9607760bc3fb1))
* [Features] **config:** make PROXYFIX_CONFIG customisable ([#713](https://github.com/reanahub/reana-server/issues/713)) ([5b6c276](https://github.com/reanahub/reana-server/commit/5b6c276f57f642cc0965f096fa59875b9599df08))
* [Features] **config:** support password-protected redis ([#713](https://github.com/reanahub/reana-server/issues/713)) ([a2aad8a](https://github.com/reanahub/reana-server/commit/a2aad8ac506b98e5c29d357cec65172b6437cc8f))
* [Features] **ext:** improve error message for db decryption error ([#713](https://github.com/reanahub/reana-server/issues/713)) ([bbab1bf](https://github.com/reanahub/reana-server/commit/bbab1bf7338e9790e2195a02e320df16db1826f6))
* [Bug fixes] **config:** do not set DEBUG programmatically ([#713](https://github.com/reanahub/reana-server/issues/713)) ([c98cbc1](https://github.com/reanahub/reana-server/commit/c98cbc1d15afca9309e4839db543ac19cd2036ce))
* [Bug fixes] **config:** read secret key from env ([#713](https://github.com/reanahub/reana-server/issues/713)) ([6ee6422](https://github.com/reanahub/reana-server/commit/6ee6422d87d38339b359ad7a306575b97f210440))
* [Bug fixes] **get_workflow_specification:** avoid returning null parameters ([#689](https://github.com/reanahub/reana-server/issues/689)) ([46633d6](https://github.com/reanahub/reana-server/commit/46633d6bcc151c73880f9ecbd2c02d2246492794))
* [Bug fixes] **reana-admin:** respect service domain when cleaning sessions ([#687](https://github.com/reanahub/reana-server/issues/687)) ([ede882d](https://github.com/reanahub/reana-server/commit/ede882d384ae0959eb8a9484b7d491baa628a1ee))
* [Bug fixes] **set_workflow_status:** publish workflows to submission queue ([#691](https://github.com/reanahub/reana-server/issues/691)) ([6e35bd7](https://github.com/reanahub/reana-server/commit/6e35bd776e17c1bc04145c68c1f5ea3ce5143b7e)), closes [#690](https://github.com/reanahub/reana-server/issues/690)
* [Bug fixes] **start:** validate endpoint parameters ([#689](https://github.com/reanahub/reana-server/issues/689)) ([d2d3673](https://github.com/reanahub/reana-server/commit/d2d3673dac8917d746ddafd84bb3660e7f83c9b6))
* [Continuous integration] **commitlint:** improve checking of merge commits ([#689](https://github.com/reanahub/reana-server/issues/689)) ([69f45fc](https://github.com/reanahub/reana-server/commit/69f45fc3aae9bc625ed733de9af13eb7c0111048))

#### reana-workflow-controller [0.9.4](https://github.com/reanahub/reana-workflow-controller/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **docker:** pin setuptools 70 ([#601](https://github.com/reanahub/reana-workflow-controller/issues/601)) ([be6a388](https://github.com/reanahub/reana-workflow-controller/commit/be6a3885f4f2e84ca77c7e09a89e5f2f06185452))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#620](https://github.com/reanahub/reana-workflow-controller/issues/620)) ([179fa89](https://github.com/reanahub/reana-workflow-controller/commit/179fa89ccc4a5e77fca9efa403f4ad2003b40db3))
* [Features] **config:** upgrade to Jupyter SciPy 7.2.2 notebook ([#614](https://github.com/reanahub/reana-workflow-controller/issues/614)) ([72f0c4c](https://github.com/reanahub/reana-workflow-controller/commit/72f0c4c69759c8abf1d67c735232e5b6c033d504))
* [Features] **helm:** allow cluster administrator to configure ingress host ([#588](https://github.com/reanahub/reana-workflow-controller/issues/588)) ([a7c9c85](https://github.com/reanahub/reana-workflow-controller/commit/a7c9c851277f3ca191c073fdc6c6d5d4149a95e8))
* [Features] **sessions:** expose user secrets in interactive sessions ([#591](https://github.com/reanahub/reana-workflow-controller/issues/591)) ([784efee](https://github.com/reanahub/reana-workflow-controller/commit/784efee4be8b4a9785d03d3d05b00f3da2b455c2))
* [Bug fixes] **config:** read secret key from env ([#615](https://github.com/reanahub/reana-workflow-controller/issues/615)) ([7df1279](https://github.com/reanahub/reana-workflow-controller/commit/7df1279f45e0981a06c3af705873c4d1d797404d))
* [Bug fixes] **manager:** avoid privilege escalation in Kubernetes jobs ([#615](https://github.com/reanahub/reana-workflow-controller/issues/615)) ([24563e5](https://github.com/reanahub/reana-workflow-controller/commit/24563e568044e29d4399f78d8c081d144f116761))
* [Bug fixes] **manager:** pass RabbitMQ connection details to workflow engine ([#615](https://github.com/reanahub/reana-workflow-controller/issues/615)) ([cf4ee73](https://github.com/reanahub/reana-workflow-controller/commit/cf4ee734788da33f15a80e1fc1f0b3233ea5a007))
* [Bug fixes] **set_workflow_status:** validate endpoint arguments ([#589](https://github.com/reanahub/reana-workflow-controller/issues/589)) ([5945d7f](https://github.com/reanahub/reana-workflow-controller/commit/5945d7fca095531b3601e551c527457f9413643c))

#### reana-workflow-engine-cwl [0.9.4](https://github.com/reanahub/reana-workflow-engine-cwl/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **docker:** pin setuptools 70 ([#287](https://github.com/reanahub/reana-workflow-engine-cwl/issues/287)) ([3c2cd8a](https://github.com/reanahub/reana-workflow-engine-cwl/commit/3c2cd8a474d167574bf8746b6430f4ae13a83e61))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#289](https://github.com/reanahub/reana-workflow-engine-cwl/issues/289)) ([f9d3688](https://github.com/reanahub/reana-workflow-engine-cwl/commit/f9d3688858e6f1ff52fa58fecd9ce233dd97b0e1))
* [Features] **task:** allow Compute4PUNCH backend options ([#277](https://github.com/reanahub/reana-workflow-engine-cwl/issues/277)) ([9b2a3d0](https://github.com/reanahub/reana-workflow-engine-cwl/commit/9b2a3d0872329e79d0b2d9a0972b0c09f08ff694))

#### reana-workflow-engine-serial [0.9.4](https://github.com/reanahub/reana-workflow-engine-serial/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **docker:** pin setuptools 70 ([#216](https://github.com/reanahub/reana-workflow-engine-serial/issues/216)) ([f94d003](https://github.com/reanahub/reana-workflow-engine-serial/commit/f94d0036ded9562155528d52f33110e43c954384))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#218](https://github.com/reanahub/reana-workflow-engine-serial/issues/218)) ([430fd04](https://github.com/reanahub/reana-workflow-engine-serial/commit/430fd04acb6485754a0cc5fa4dbeefd3aaa022e4))
* [Features] **tasks:** allow Compute4PUNCH backend options ([#210](https://github.com/reanahub/reana-workflow-engine-serial/issues/210)) ([a6313f2](https://github.com/reanahub/reana-workflow-engine-serial/commit/a6313f22dcdcab08a84b3dd6c8ce7386122d7400))

#### reana-workflow-engine-snakemake [0.9.4](https://github.com/reanahub/reana-workflow-engine-snakemake/compare/0.9.3...0.9.4) (2024-11-29)

* [Build] **docker:** fix XRootD repository location ([#95](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/95)) ([69fea32](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/69fea329dd9bf91ff9eb1de9ac741262512a872a))
* [Build] **docker:** pin setuptools 70 ([#102](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/102)) ([b27c9cf](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/b27c9cfa21603ecc1554931f23c945d3f9e256d6))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#104](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/104)) ([fb9efc8](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/fb9efc8267c24ce65e8d188a5171d8abd5531cd7))
* [Features] **executor:** allow Compute4PUNCH backend options ([#97](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/97)) ([4b00c52](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/4b00c523eb8750f49262471a43c9deefad1021d3))
* [Bug fixes] **executor:** override default resources to remove mem/disk ([#91](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/91)) ([572a83f](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/572a83f5190c7cae95a4607b792f4b6e0c39262c)), closes [#90](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/90)

#### reana-workflow-engine-yadage [0.9.5](https://github.com/reanahub/reana-workflow-engine-yadage/compare/0.9.4...0.9.5) (2024-11-29)

* [Build] **docker:** pin setuptools 70 ([#274](https://github.com/reanahub/reana-workflow-engine-yadage/issues/274)) ([bc505d8](https://github.com/reanahub/reana-workflow-engine-yadage/commit/bc505d84a4092610e883e766ad08d2efefe8d908))
* [Build] **python:** bump shared REANA packages as of 2024-11-28 ([#276](https://github.com/reanahub/reana-workflow-engine-yadage/issues/276)) ([5911143](https://github.com/reanahub/reana-workflow-engine-yadage/commit/59111432c2c5a7fea98a71ffb2d78a9e7c1a47af))
* [Features] **externalbackend:** allow Compute4PUNCH backend options ([#269](https://github.com/reanahub/reana-workflow-engine-yadage/issues/269)) ([1ce8e6a](https://github.com/reanahub/reana-workflow-engine-yadage/commit/1ce8e6a41f14996c50c53fcd7e84565626756ace))

## [0.9.3](https://github.com/reanahub/reana/compare/0.9.2...0.9.3) (2024-03-13)

### :sparkles: What's new in REANA 0.9.3

REANA 0.9.3 is a minor update that upgrades Snakemake workflow engine to
version 7, improves job submission performance for massively-parallel
workflows, improves the clean-up processing for stopped and failed workflows,
and brings other minor improvements and bug fixes.

Please see the [REANA 0.9.3 release blog
post](https://blog.reana.io/posts/2024/reana-0.9.3) for more information.

### :zap: Detailed changelog for REANA 0.9.3 components

#### reana [0.9.3](https://github.com/reanahub/reana/compare/0.9.2...0.9.3) (2024-03-13)

* [Build] **helm:** add support for Kubernetes 1.29 ([#775](https://github.com/reanahub/reana/issues/775)) ([ae90500](https://github.com/reanahub/reana/commit/ae90500acbc101913df1e0b25aa3f2d48de997f0))
* [Features] **helm:** add value to customise env vars of job controller ([#781](https://github.com/reanahub/reana/issues/781)) ([634691f](https://github.com/reanahub/reana/commit/634691fd32cfb08d59eafbae66f23ebc384ca84b))
* [Features] **helm:** add value to customise PostgreSQL docker image ([#774](https://github.com/reanahub/reana/issues/774)) ([07a191f](https://github.com/reanahub/reana/commit/07a191f19c60ac5d11cf1373ef8feaa16b80f0ee)), closes [#773](https://github.com/reanahub/reana/issues/773)
* [Features] **helm:** add value to customise URL of privacy notice ([#778](https://github.com/reanahub/reana/issues/778)) ([650ddbd](https://github.com/reanahub/reana/commit/650ddbd32441251e3d2ff64d8fce463dedb24e51))
* [Features] **helm:** add values to customise env vars of workflow engines ([#781](https://github.com/reanahub/reana/issues/781)) ([35ee032](https://github.com/reanahub/reana/commit/35ee032da142916b4c966b2a2077a720a5710664))
* [Features] **helm:** use PostgreSQL 14.10 in local dev deployment ([#774](https://github.com/reanahub/reana/issues/774)) ([43ead8a](https://github.com/reanahub/reana/commit/43ead8ab3d2167458ffa590259b614ade233e853)), closes [#744](https://github.com/reanahub/reana/issues/744)
* [Features] **reana-dev:** add `git-aggregate-changelog` ([#789](https://github.com/reanahub/reana/issues/789)) ([6210b11](https://github.com/reanahub/reana/commit/6210b1113e5ad03dc71b604a7d7e9834cfe0fa5d))
* [Features] **reana-dev:** add date to commits bumping dependencies ([#787](https://github.com/reanahub/reana/issues/787)) ([a4cb84c](https://github.com/reanahub/reana/commit/a4cb84cf5967658365f4963fd7da179747bb764e))
* [Bug fixes] **reana-dev:** add PR number in commits bumping shared modules ([#783](https://github.com/reanahub/reana/issues/783)) ([57c6755](https://github.com/reanahub/reana/commit/57c67555e7e2055baeb2ebb6cd7bb0e4ba632a2c))
* [Bug fixes] **reana-dev:** create commits that conform to conventional style ([#777](https://github.com/reanahub/reana/issues/777)) ([86d0133](https://github.com/reanahub/reana/commit/86d01331877212baf2081dbddc37f3de20983b56))
* [Bug fixes] **reana-dev:** delete extra files with git-submodule --update ([#764](https://github.com/reanahub/reana/issues/764)) ([e5680ce](https://github.com/reanahub/reana/commit/e5680ce8bd1a9f80dde4ca448f9fc8d21aa1c6ca))
* [Bug fixes] **reana-dev:** detect number of already open PR in commit suffix ([#783](https://github.com/reanahub/reana/issues/783)) ([c533c34](https://github.com/reanahub/reana/commit/c533c34c85360cec0646f4318b1e6653407f6703))
* [Bug fixes] **reana-dev:** update container image labels when releasing ([#765](https://github.com/reanahub/reana/issues/765)) ([fe6bc2c](https://github.com/reanahub/reana/commit/fe6bc2c397e4af2d873761001bfe485e819211be))
* [Code refactoring] **docs:** move from reST to Markdown ([#776](https://github.com/reanahub/reana/issues/776)) ([79aedb9](https://github.com/reanahub/reana/commit/79aedb9ef2ba0c8a933fe2cac334bd51cd32dd85))
* [Code style] **black:** format with black v24 ([#772](https://github.com/reanahub/reana/issues/772)) ([311e157](https://github.com/reanahub/reana/commit/311e1573867b74d722e04835268d5686e5f64f15))
* [Continuous integration] **commitlint:** addition of commit message linter ([#767](https://github.com/reanahub/reana/issues/767)) ([be77666](https://github.com/reanahub/reana/commit/be77666bb80601c0211674a59a3f91d2609712f9))
* [Continuous integration] **commitlint:** allow release commit style ([#785](https://github.com/reanahub/reana/issues/785)) ([a6f95ac](https://github.com/reanahub/reana/commit/a6f95aca9ca1b3fb1663ee2fa7d876ff0da2bf02))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#771](https://github.com/reanahub/reana/issues/771)) ([2c34634](https://github.com/reanahub/reana/commit/2c34634465723d1b9aa3858ce3898625f4ba572f))
* [Continuous integration] **release-please:** initial configuration ([#767](https://github.com/reanahub/reana/issues/767)) ([bb45539](https://github.com/reanahub/reana/commit/bb455393ac1b4d149cfef4df6e96ae730c25501c))
* [Continuous integration] **release-please:** update version in Helm Chart ([#770](https://github.com/reanahub/reana/issues/770)) ([09c9210](https://github.com/reanahub/reana/commit/09c9210d68e29d094c0e76a4002b17a21fcda701))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#771](https://github.com/reanahub/reana/issues/771)) ([035d51c](https://github.com/reanahub/reana/commit/035d51ca95dbab1c225316667ea2d199d924c851))
* [Documentation] **authors:** complete list of contributors ([#779](https://github.com/reanahub/reana/issues/779)) ([123eae8](https://github.com/reanahub/reana/commit/123eae8d4d97846f895ba652bdf30df35dcd7c00))
* [Documentation] **chat:** remove Gitter ([#782](https://github.com/reanahub/reana/issues/782)) ([aba8ac2](https://github.com/reanahub/reana/commit/aba8ac2ae1b5cee0a8970edb2c85453657deb159))

#### reana-client [0.9.3](https://github.com/reanahub/reana-client/compare/0.9.2...0.9.3) (2024-03-13)

* [Build] **appimage:** upgrade to Python 3.8.18 ([#704](https://github.com/reanahub/reana-client/issues/704)) ([783c17a](https://github.com/reanahub/reana-client/commit/783c17a97c265d0d3cfe97857dc414c6bd7c8b11))
* [Bug fixes] **status:** display correct duration of stopped workflows ([#701](https://github.com/reanahub/reana-client/issues/701)) ([b53def8](https://github.com/reanahub/reana-client/commit/b53def8dd3246b10d4da0f2367710af0911e284c)), closes [#699](https://github.com/reanahub/reana-client/issues/699)
* [Code refactoring] **docs:** move from reST to Markdown ([#703](https://github.com/reanahub/reana-client/issues/703)) ([c9c4d53](https://github.com/reanahub/reana-client/commit/c9c4d530eb3e1e3d6996fe71821116815c8eaba3))
* [Code style] **black:** format with black v24 ([#702](https://github.com/reanahub/reana-client/issues/702)) ([02dc830](https://github.com/reanahub/reana-client/commit/02dc83009a6477c1ae045f4e1a6ea9f9e66640fb))
* [Test suite] **snakemake:** allow running Snakemake 7 tests on Python 3.11+ ([#700](https://github.com/reanahub/reana-client/issues/700)) ([8ad7ff1](https://github.com/reanahub/reana-client/commit/8ad7ff19e98d1f9231af65bf608d408031546a3e)), closes [#655](https://github.com/reanahub/reana-client/issues/655)
* [Continuous integration] **commitlint:** addition of commit message linter ([#695](https://github.com/reanahub/reana-client/issues/695)) ([2de7d61](https://github.com/reanahub/reana-client/commit/2de7d61db96693e8ee9c3ac555aef9dbfd7bb4bc))
* [Continuous integration] **commitlint:** allow release commit style ([#708](https://github.com/reanahub/reana-client/issues/708)) ([f552752](https://github.com/reanahub/reana-client/commit/f55275296cd6cc72b4d21d89f51442842cb15d30))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#698](https://github.com/reanahub/reana-client/issues/698)) ([fa5b7c7](https://github.com/reanahub/reana-client/commit/fa5b7c76eb25bfb1591e6fae4a142d975e14b937))
* [Continuous integration] **pytest:** install `tests` package variant instead of `all` ([#703](https://github.com/reanahub/reana-client/issues/703)) ([fe0b00a](https://github.com/reanahub/reana-client/commit/fe0b00af1ad7b79ec607de7b810f597a3d6df93a))
* [Continuous integration] **release-please:** initial configuration ([#695](https://github.com/reanahub/reana-client/issues/695)) ([5b278f1](https://github.com/reanahub/reana-client/commit/5b278f131b59d3ecfd3c7f129040a126cd01b60a))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#698](https://github.com/reanahub/reana-client/issues/698)) ([fe696ea](https://github.com/reanahub/reana-client/commit/fe696eae4cef119b29784ab80ec03d3f4cc089ea))
* [Documentation] **authors:** complete list of contributors ([#705](https://github.com/reanahub/reana-client/issues/705)) ([875997c](https://github.com/reanahub/reana-client/commit/875997c06e657d3e19e1af32324127caa2b1a9c5))

#### reana-commons [0.9.8](https://github.com/reanahub/reana-commons/compare/0.9.7...0.9.8) (2024-03-01)

* [Build] **python:** change extra names to comply with PEP 685 ([#446](https://github.com/reanahub/reana-commons/issues/446)) ([9dad6da](https://github.com/reanahub/reana-commons/commit/9dad6da7b80bc07423d45dab7b6799911740a082))
* [Build] **python:** require smart-open&lt;7 for Python 3.6 ([#446](https://github.com/reanahub/reana-commons/issues/446)) ([17fd581](https://github.com/reanahub/reana-commons/commit/17fd581d4928d5c377f67bcb77c4f245e661c395))
* [Build] **python:** restore snakemake `reports` extra ([#446](https://github.com/reanahub/reana-commons/issues/446)) ([904178f](https://github.com/reanahub/reana-commons/commit/904178fe454b9af39164a0c327f1ecd1663132af))
* [Continuous integration] **commitlint:** allow release commit style ([#447](https://github.com/reanahub/reana-commons/issues/447)) ([1208ccf](https://github.com/reanahub/reana-commons/commit/1208ccf2de844afe788d7bbccbd4f63b24af427e))

#### reana-commons [0.9.7](https://github.com/reanahub/reana-commons/compare/0.9.6...0.9.7) (2024-02-20)

* [Build] **snakemake:** require pulp&lt;2.8.0 ([#444](https://github.com/reanahub/reana-commons/issues/444)) ([5daa109](https://github.com/reanahub/reana-commons/commit/5daa109a58066126c2d8a35e7cd7da70d4137f62))
* [Documentation] **authors:** complete list of contributors ([#442](https://github.com/reanahub/reana-commons/issues/442)) ([4a74c10](https://github.com/reanahub/reana-commons/commit/4a74c10e7a248f580778ebc772bffe94e533e7ed))

#### reana-commons [0.9.6](https://github.com/reanahub/reana-commons/compare/0.9.5...0.9.6) (2024-02-13)

* [Features] **config:** allow customisation of runtime group name ([#440](https://github.com/reanahub/reana-commons/issues/440)) ([5cec305](https://github.com/reanahub/reana-commons/commit/5cec30561ba21e2ea695e20eaea8171226f06e52))
* [Features] **snakemake:** upgrade to Snakemake 7.32.4 ([#435](https://github.com/reanahub/reana-commons/issues/435)) ([20ae9ce](https://github.com/reanahub/reana-commons/commit/20ae9cebf19a1fdb77ad08956db04ef026521b5d))
* [Bug fixes] **cache:** handle deleted files when calculating access times ([#437](https://github.com/reanahub/reana-commons/issues/437)) ([698900f](https://github.com/reanahub/reana-commons/commit/698900fc63e20bd54dcc4a5faa6cac0be5d0d8de))
* [Code refactoring] **docs:** move from reST to Markdown ([#441](https://github.com/reanahub/reana-commons/issues/441)) ([36ce4e0](https://github.com/reanahub/reana-commons/commit/36ce4e0a86484e3a7006e20545a892424ce0f3a2))
* [Continuous integration] **commitlint:** addition of commit message linter ([#432](https://github.com/reanahub/reana-commons/issues/432)) ([a67906f](https://github.com/reanahub/reana-commons/commit/a67906fe8620e1f624e24e8a4511694a9b60378d))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#438](https://github.com/reanahub/reana-commons/issues/438)) ([d3035dc](https://github.com/reanahub/reana-commons/commit/d3035dc12cecf16edcbec462dfdb1386da16f6d6))
* [Continuous integration] **release-please:** initial configuration ([#432](https://github.com/reanahub/reana-commons/issues/432)) ([687f2f4](https://github.com/reanahub/reana-commons/commit/687f2f4ea8c5c49a70c6f121faf7e59a98dd3138))
* [Continuous integration] **shellcheck:** check all shell scripts recursively ([#436](https://github.com/reanahub/reana-commons/issues/436)) ([709a685](https://github.com/reanahub/reana-commons/commit/709a685b3a8586b069a98c0338283a6bd2721005))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#438](https://github.com/reanahub/reana-commons/issues/438)) ([85d9a2a](https://github.com/reanahub/reana-commons/commit/85d9a2a68e3929f442e03d5422a37ffd6b7169c6))

#### reana-commons 0.9.5 (2023-12-15)

* Fixes installation by pinning `bravado-core` to versions lower than 6.1.1.

#### reana-db [0.9.4](https://github.com/reanahub/reana-db/compare/0.9.3...0.9.4) (2024-03-01)

* [Code refactoring] **docs:** move from reST to Markdown ([#225](https://github.com/reanahub/reana-db/issues/225)) ([b48eb55](https://github.com/reanahub/reana-db/commit/b48eb55f7a1b1bbdde0e0a458852349a439a511e))
* [Code style] **black:** format with black v24 ([#224](https://github.com/reanahub/reana-db/issues/224)) ([cc60522](https://github.com/reanahub/reana-db/commit/cc6052242fd14cf3413b793d0aa32a24871fe1b1))
* [Continuous integration] **commitlint:** addition of commit message linter ([#218](https://github.com/reanahub/reana-db/issues/218)) ([ee0f7e5](https://github.com/reanahub/reana-db/commit/ee0f7e5e106e0be619779bfa2133415feecc323b))
* [Continuous integration] **commitlint:** allow release commit style ([#229](https://github.com/reanahub/reana-db/issues/229)) ([adf15d7](https://github.com/reanahub/reana-db/commit/adf15d7c6457eddadc3da1aa8b95b74cfc1239fb))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#223](https://github.com/reanahub/reana-db/issues/223)) ([3d513f6](https://github.com/reanahub/reana-db/commit/3d513f6cda44e9e40b3c8f3967fcb87d113287ec))
* [Continuous integration] **pytest:** move to PostgreSQL 14.10 ([#226](https://github.com/reanahub/reana-db/issues/226)) ([4dac889](https://github.com/reanahub/reana-db/commit/4dac88953754c0810d3502e8e511ec90c27c2b43))
* [Continuous integration] **release-please:** initial configuration ([#218](https://github.com/reanahub/reana-db/issues/218)) ([7c616d6](https://github.com/reanahub/reana-db/commit/7c616d67fac642656f56d37422ba69c4a8d4fa20))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#223](https://github.com/reanahub/reana-db/issues/223)) ([b62ee1e](https://github.com/reanahub/reana-db/commit/b62ee1e3be44628265bf5ada7e0b7eb88e283c00))
* [Documentation] **authors:** complete list of contributors ([#227](https://github.com/reanahub/reana-db/issues/227)) ([3fbcf65](https://github.com/reanahub/reana-db/commit/3fbcf65db735146d54078cae4c5b9c8968ead055))

#### reana-job-controller [0.9.3](https://github.com/reanahub/reana-job-controller/compare/0.9.2...0.9.3) (2024-03-04)

* [Build] **certificates:** update expired CERN Grid CA certificate ([#440](https://github.com/reanahub/reana-job-controller/issues/440)) ([8d6539a](https://github.com/reanahub/reana-job-controller/commit/8d6539a94af035aca1191c9a6a7ff43791a3c930)), closes [#439](https://github.com/reanahub/reana-job-controller/issues/439)
* [Build] **docker:** non-editable submodules in "latest" mode ([#416](https://github.com/reanahub/reana-job-controller/issues/416)) ([3bdda63](https://github.com/reanahub/reana-job-controller/commit/3bdda6367d9a4682028a2a7df7268e4c9b42ef6c))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#442](https://github.com/reanahub/reana-job-controller/issues/442)) ([de119eb](https://github.com/reanahub/reana-job-controller/commit/de119eb8f663dcfe1a126747a7c404e39ece47c0))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#442](https://github.com/reanahub/reana-job-controller/issues/442)) ([fc77628](https://github.com/reanahub/reana-job-controller/commit/fc776284abe15030581d5adf4aa575f4f3a1c756))
* [Features] **shutdown:** stop all running jobs before stopping workflow ([#423](https://github.com/reanahub/reana-job-controller/issues/423)) ([866675b](https://github.com/reanahub/reana-job-controller/commit/866675b7288e840130cfee851f4a248a9ae2617d))
* [Bug fixes] **database:** limit the number of open database connections ([#437](https://github.com/reanahub/reana-job-controller/issues/437)) ([980f749](https://github.com/reanahub/reana-job-controller/commit/980f74982b75176c5958f09bc581e941cdf44310))
* [Performance improvements] **cache:** avoid caching jobs when the cache is disabled ([#435](https://github.com/reanahub/reana-job-controller/issues/435)) ([553468f](https://github.com/reanahub/reana-job-controller/commit/553468f55f6b63cebba45ccd460593131e5dcfea)), closes [#422](https://github.com/reanahub/reana-job-controller/issues/422)
* [Code refactoring] **db:** set job status also in the main database ([#423](https://github.com/reanahub/reana-job-controller/issues/423)) ([9d6fc99](https://github.com/reanahub/reana-job-controller/commit/9d6fc99063deb468fe9d45d9ad626c745c7bd827))
* [Code refactoring] **docs:** move from reST to Markdown ([#428](https://github.com/reanahub/reana-job-controller/issues/428)) ([4732884](https://github.com/reanahub/reana-job-controller/commit/4732884a3da52694fb86d72873eceef3ad2deb27))
* [Code refactoring] **monitor:** centralise logs and status updates ([#423](https://github.com/reanahub/reana-job-controller/issues/423)) ([3685b01](https://github.com/reanahub/reana-job-controller/commit/3685b01a57e1d0b1bd363534ff331b988e04719e))
* [Code refactoring] **monitor:** move fetching of logs to job-manager ([#423](https://github.com/reanahub/reana-job-controller/issues/423)) ([1fc117e](https://github.com/reanahub/reana-job-controller/commit/1fc117ebb3dd908a01ee3fd539fa24a07cdb4d16))
* [Code style] **black:** format with black v24 ([#426](https://github.com/reanahub/reana-job-controller/issues/426)) ([8a2757e](https://github.com/reanahub/reana-job-controller/commit/8a2757ee8bf52d1d5189f1dd1d690cb8922599cb))
* [Continuous integration] **commitlint:** addition of commit message linter ([#417](https://github.com/reanahub/reana-job-controller/issues/417)) ([f547d3b](https://github.com/reanahub/reana-job-controller/commit/f547d3bc25f438203252ea149cf6c6e5d2428189))
* [Continuous integration] **commitlint:** allow release commit style ([#443](https://github.com/reanahub/reana-job-controller/issues/443)) ([0fc9794](https://github.com/reanahub/reana-job-controller/commit/0fc9794bfbe2799bb9666ec5b2ff1dd15def8c34))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#425](https://github.com/reanahub/reana-job-controller/issues/425)) ([35bc1c5](https://github.com/reanahub/reana-job-controller/commit/35bc1c5acb1aa8ff51689142a007da66e49d8d2b))
* [Continuous integration] **pytest:** move to PostgreSQL 14.10 ([#429](https://github.com/reanahub/reana-job-controller/issues/429)) ([42622fa](https://github.com/reanahub/reana-job-controller/commit/42622fa1597e49fae36c625941188be5a093eda9))
* [Continuous integration] **release-please:** initial configuration ([#417](https://github.com/reanahub/reana-job-controller/issues/417)) ([fca6f74](https://github.com/reanahub/reana-job-controller/commit/fca6f74aa0d0e55e41d96b0e79c66a5cb3517189))
* [Continuous integration] **release-please:** update version in Dockerfile/OpenAPI specs ([#421](https://github.com/reanahub/reana-job-controller/issues/421)) ([e6742f2](https://github.com/reanahub/reana-job-controller/commit/e6742f2911df46dfbef3b7e9104330d58e2b4211))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#425](https://github.com/reanahub/reana-job-controller/issues/425)) ([8e74a85](https://github.com/reanahub/reana-job-controller/commit/8e74a85c90df00c8734a6cdd81597f583d11d566))
* [Documentation] **authors:** complete list of contributors ([#434](https://github.com/reanahub/reana-job-controller/issues/434)) ([b9f8364](https://github.com/reanahub/reana-job-controller/commit/b9f83647fa8fc337140da5c3f2814ea24a15c5d5))

#### reana-message-broker [0.9.3](https://github.com/reanahub/reana-message-broker/compare/0.9.2...0.9.3) (2024-03-01)

* [Bug fixes] **startup:** handle signals for graceful shutdown ([#59](https://github.com/reanahub/reana-message-broker/issues/59)) ([abb8969](https://github.com/reanahub/reana-message-broker/commit/abb8969c5fa817fb2db5143df53d89d898225645))
* [Code refactoring] **docs:** move from reST to Markdown ([#65](https://github.com/reanahub/reana-message-broker/issues/65)) ([e5bd869](https://github.com/reanahub/reana-message-broker/commit/e5bd8695a0c4d6184e83eef1fbb410566ffa370d))
* [Continuous integration] **commitlint:** addition of commit message linter ([#60](https://github.com/reanahub/reana-message-broker/issues/60)) ([a9ee4bb](https://github.com/reanahub/reana-message-broker/commit/a9ee4bb308bc8f702a1ea56d62957c218faf72eb))
* [Continuous integration] **commitlint:** allow release commit style ([#67](https://github.com/reanahub/reana-message-broker/issues/67)) ([600aa01](https://github.com/reanahub/reana-message-broker/commit/600aa01dcd3bdc029a49b0f7667edf4953387920))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#64](https://github.com/reanahub/reana-message-broker/issues/64)) ([8283064](https://github.com/reanahub/reana-message-broker/commit/828306458ede34ee77617acb624b73f258235d0e))
* [Continuous integration] **release-please:** initial configuration ([#60](https://github.com/reanahub/reana-message-broker/issues/60)) ([02b3595](https://github.com/reanahub/reana-message-broker/commit/02b35957d01e40f3bf00a6ffc5a40fe3d7f7dde2))
* [Continuous integration] **release-please:** update version in Dockerfile ([#63](https://github.com/reanahub/reana-message-broker/issues/63)) ([548f3e1](https://github.com/reanahub/reana-message-broker/commit/548f3e13f797b733779113b96509126897fbe526))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#64](https://github.com/reanahub/reana-message-broker/issues/64)) ([8a2a7fc](https://github.com/reanahub/reana-message-broker/commit/8a2a7fc6e78d49059e22f9a6b14ac4395e48e600))
* [Documentation] **authors:** complete list of contributors ([#66](https://github.com/reanahub/reana-message-broker/issues/66)) ([56fbc8c](https://github.com/reanahub/reana-message-broker/commit/56fbc8c48acc687dbf7d228b2cfe19a6db50a01f))

#### reana-server [0.9.3](https://github.com/reanahub/reana-server/compare/0.9.2...0.9.3) (2024-03-04)

* [Build] **deps:** pin invenio-userprofiles to 1.2.4 ([#665](https://github.com/reanahub/reana-server/issues/665)) ([d6cb168](https://github.com/reanahub/reana-server/commit/d6cb16854aea78d852ab43987a44933a9d6fbcad))
* [Build] **docker:** non-editable submodules in "latest" mode ([#656](https://github.com/reanahub/reana-server/issues/656)) ([d16fefb](https://github.com/reanahub/reana-server/commit/d16fefb421e1d0cc712006c6a697ea67057b1f6c))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#674](https://github.com/reanahub/reana-server/issues/674)) ([f40b82f](https://github.com/reanahub/reana-server/commit/f40b82f983d295348a4a5a537b4147a9dc8b6dae))
* [Build] **python:** bump shared modules ([#676](https://github.com/reanahub/reana-server/issues/676)) ([47ad3ca](https://github.com/reanahub/reana-server/commit/47ad3caab04119568b0f790075784aae59c3818d))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#674](https://github.com/reanahub/reana-server/issues/674)) ([aa18394](https://github.com/reanahub/reana-server/commit/aa18394458d56806913e224e1b6651a177d18b39))
* [Code refactoring] **docs:** move from reST to Markdown ([#671](https://github.com/reanahub/reana-server/issues/671)) ([b6d1799](https://github.com/reanahub/reana-server/commit/b6d1799552085e1a9c2ad53eafcd572f1af4f3bf))
* [Code style] **black:** format with black v24 ([#670](https://github.com/reanahub/reana-server/issues/670)) ([6d2b898](https://github.com/reanahub/reana-server/commit/6d2b898b2322e6677739fdb1c3bd3916a3cf0887))
* [Continuous integration] **commitlint:** addition of commit message linter ([#665](https://github.com/reanahub/reana-server/issues/665)) ([2b43ecc](https://github.com/reanahub/reana-server/commit/2b43eccdd7587970f92093b4d315a7a90b5f45ac))
* [Continuous integration] **commitlint:** allow release commit style ([#675](https://github.com/reanahub/reana-server/issues/675)) ([e0299ef](https://github.com/reanahub/reana-server/commit/e0299efb273f2c95f88f86261c97a4bc6100786d))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#669](https://github.com/reanahub/reana-server/issues/669)) ([87c6145](https://github.com/reanahub/reana-server/commit/87c6145e636d852ba5fd5ca6fa2cfc23ff6563d2))
* [Continuous integration] **pytest:** move to PostgreSQL 14.10 ([#672](https://github.com/reanahub/reana-server/issues/672)) ([e888ddd](https://github.com/reanahub/reana-server/commit/e888ddd70d8ca17d4567c24b7d78a57bf6f8e060))
* [Continuous integration] **release-please:** initial configuration ([#665](https://github.com/reanahub/reana-server/issues/665)) ([1d5e7c5](https://github.com/reanahub/reana-server/commit/1d5e7c5f4c3d471d0b2028274ec1785b53552d89))
* [Continuous integration] **release-please:** update version in Dockerfile/OpenAPI specs ([#668](https://github.com/reanahub/reana-server/issues/668)) ([3b3dc41](https://github.com/reanahub/reana-server/commit/3b3dc418f40d5ce461e4a7418178f6a8cec2721f))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#669](https://github.com/reanahub/reana-server/issues/669)) ([d7eac6b](https://github.com/reanahub/reana-server/commit/d7eac6b26742797cb1b2c7077071fc3d2053aff1))
* [Documentation] **authors:** complete list of contributors ([#673](https://github.com/reanahub/reana-server/issues/673)) ([71b3f38](https://github.com/reanahub/reana-server/commit/71b3f387b0816e23a3315c379ed45af0bb6661a3))

#### reana-ui [0.9.4](https://github.com/reanahub/reana-ui/compare/0.9.3...0.9.4) (2024-03-04)

* [Build] **package:** require jsroot&lt;7.6.0 ([#399](https://github.com/reanahub/reana-ui/issues/399)) ([d53b290](https://github.com/reanahub/reana-ui/commit/d53b290f7264e5da8e7b31c6ef2015748146e2f0))
* [Build] **package:** update yarn.lock ([#399](https://github.com/reanahub/reana-ui/issues/399)) ([10e41b1](https://github.com/reanahub/reana-ui/commit/10e41b17cc45cb43fafa5f755c2730aa6c047933))
* [Features] **footer:** link privacy notice to configured URL ([#393](https://github.com/reanahub/reana-ui/issues/393)) ([f0edde6](https://github.com/reanahub/reana-ui/commit/f0edde6bf4ceb8a92915446d0353df009919b8f3)), closes [#392](https://github.com/reanahub/reana-ui/issues/392)
* [Bug fixes] **launcher:** remove dollar sign in generated Markdown ([#389](https://github.com/reanahub/reana-ui/issues/389)) ([8ad4afd](https://github.com/reanahub/reana-ui/commit/8ad4afdf9053a3736e4df036646aa114260f79d9))
* [Bug fixes] **progress:** update failed workflows duration using finish time ([#387](https://github.com/reanahub/reana-ui/issues/387)) ([809fdc5](https://github.com/reanahub/reana-ui/commit/809fdc5e8b35ef03490921d15febcdb819fa6df7)), closes [#386](https://github.com/reanahub/reana-ui/issues/386)
* [Bug fixes] **router:** show 404 page for invalid URLs ([#382](https://github.com/reanahub/reana-ui/issues/382)) ([c18e81d](https://github.com/reanahub/reana-ui/commit/c18e81ded87db6fbbbf06237d747f9655e0e5cc9)), closes [#379](https://github.com/reanahub/reana-ui/issues/379)
* [Code refactoring] **docs:** move from reST to Markdown ([#391](https://github.com/reanahub/reana-ui/issues/391)) ([8d58277](https://github.com/reanahub/reana-ui/commit/8d582775ab1a0779601e37f9b9498f76cc5ce4cd))
* [Continuous integration] **commitlint:** addition of commit message linter ([#380](https://github.com/reanahub/reana-ui/issues/380)) ([1c9ec74](https://github.com/reanahub/reana-ui/commit/1c9ec7493a28c8c482acb6a90e4c4baf16bf9507))
* [Continuous integration] **commitlint:** allow release commit style ([#400](https://github.com/reanahub/reana-ui/issues/400)) ([426a2b0](https://github.com/reanahub/reana-ui/commit/426a2b0c3c401c52a3ad39fa7d5c5d3834eb2082))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#390](https://github.com/reanahub/reana-ui/issues/390)) ([e938f60](https://github.com/reanahub/reana-ui/commit/e938f60440bb8c48ac8f00637e44d5f34980137e))
* [Continuous integration] **release-please:** initial configuration ([#380](https://github.com/reanahub/reana-ui/issues/380)) ([db2e82b](https://github.com/reanahub/reana-ui/commit/db2e82b454ba80b93895835e7c95ae96f3ff5dc9))
* [Continuous integration] **release-please:** switch to `simple` release strategy ([#383](https://github.com/reanahub/reana-ui/issues/383)) ([2c64085](https://github.com/reanahub/reana-ui/commit/2c64085dd8dc70ceaf775b527f5467ae297e09e5))
* [Continuous integration] **release-please:** update version in package.json and Dockerfile ([#385](https://github.com/reanahub/reana-ui/issues/385)) ([5d232af](https://github.com/reanahub/reana-ui/commit/5d232aff36d1f795df1fc8736ae3825a2b763750))
* [Continuous integration] **shellcheck:** exclude node_modules from the analyzed paths ([#387](https://github.com/reanahub/reana-ui/issues/387)) ([8913e4d](https://github.com/reanahub/reana-ui/commit/8913e4dd58250bf30318539c8f75abda0b024e43))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#390](https://github.com/reanahub/reana-ui/issues/390)) ([7b5f29e](https://github.com/reanahub/reana-ui/commit/7b5f29ebc604a2d27d76f8a51b437c3e561fec32))
* [Documentation] **authors:** complete list of contributors ([#396](https://github.com/reanahub/reana-ui/issues/396)) ([814d68e](https://github.com/reanahub/reana-ui/commit/814d68ef5e2103a5f33e0dcf97bd8ffd777db78f))

#### reana-workflow-controller [0.9.3](https://github.com/reanahub/reana-workflow-controller/compare/0.9.2...0.9.3) (2024-03-04)

* [Build] **docker:** non-editable submodules in "latest" mode ([#551](https://github.com/reanahub/reana-workflow-controller/issues/551)) ([af74d0b](https://github.com/reanahub/reana-workflow-controller/commit/af74d0b887d02109ce96c91ef8fdf99e4eb4ff34))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#574](https://github.com/reanahub/reana-workflow-controller/issues/574)) ([1373f4c](https://github.com/reanahub/reana-workflow-controller/commit/1373f4c3ea9480cc7ccb05ab12fc62a029e1f792))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#574](https://github.com/reanahub/reana-workflow-controller/issues/574)) ([e31d903](https://github.com/reanahub/reana-workflow-controller/commit/e31d9038280a68ff84595caa64f010a4f25fc63a))
* [Features] **manager:** call shutdown endpoint before workflow stop ([#559](https://github.com/reanahub/reana-workflow-controller/issues/559)) ([719fa37](https://github.com/reanahub/reana-workflow-controller/commit/719fa370839dd29ce8071b2d1e203ff37c5ff4f1))
* [Features] **manager:** increase termination period of run-batch pods ([#572](https://github.com/reanahub/reana-workflow-controller/issues/572)) ([f05096a](https://github.com/reanahub/reana-workflow-controller/commit/f05096ac7d5c6e7a535772966ccbbb2e07a325ef))
* [Features] **manager:** pass custom env variables to job controller ([#571](https://github.com/reanahub/reana-workflow-controller/issues/571)) ([646f071](https://github.com/reanahub/reana-workflow-controller/commit/646f071feb61c7b901cc8979b02bc846a3f0a343))
* [Features] **manager:** pass custom env variables to workflow engines ([#571](https://github.com/reanahub/reana-workflow-controller/issues/571)) ([cb9369b](https://github.com/reanahub/reana-workflow-controller/commit/cb9369bb3ca6beb70d0693fef277df1958121169))
* [Bug fixes] **manager:** graceful shutdown of job-controller ([#559](https://github.com/reanahub/reana-workflow-controller/issues/559)) ([817b019](https://github.com/reanahub/reana-workflow-controller/commit/817b019b3745862436e99570c10c6d8ea35533f4))
* [Bug fixes] **manager:** use valid group name when calling `groupadd` ([#566](https://github.com/reanahub/reana-workflow-controller/issues/566)) ([73a9929](https://github.com/reanahub/reana-workflow-controller/commit/73a9929a742e18a482824c2ca9a7c52f1f46227e)), closes [#561](https://github.com/reanahub/reana-workflow-controller/issues/561)
* [Bug fixes] **stop:** store engine logs of stopped workflow ([#563](https://github.com/reanahub/reana-workflow-controller/issues/563)) ([199c163](https://github.com/reanahub/reana-workflow-controller/commit/199c16313d97932f80080585a0c617b6b0e3a78d)), closes [#560](https://github.com/reanahub/reana-workflow-controller/issues/560)
* [Code refactoring] **consumer:** do not update status of jobs ([#559](https://github.com/reanahub/reana-workflow-controller/issues/559)) ([5992034](https://github.com/reanahub/reana-workflow-controller/commit/599203403576784f6efabd158df7282431265cdc))
* [Code refactoring] **docs:** move from reST to Markdown ([#567](https://github.com/reanahub/reana-workflow-controller/issues/567)) ([4fbdb74](https://github.com/reanahub/reana-workflow-controller/commit/4fbdb74a5351155b7e0ac4ac97114a8fa3ec60f5))
* [Code style] **black:** format with black v24 ([#564](https://github.com/reanahub/reana-workflow-controller/issues/564)) ([2329437](https://github.com/reanahub/reana-workflow-controller/commit/23294373b384e19280c00f3116100816e7277e40))
* [Continuous integration] **commitlint:** addition of commit message linter ([#555](https://github.com/reanahub/reana-workflow-controller/issues/555)) ([b9df20a](https://github.com/reanahub/reana-workflow-controller/commit/b9df20a78d36b6fb664fc69127ace5d9cdd73830))
* [Continuous integration] **commitlint:** allow release commit style ([#575](https://github.com/reanahub/reana-workflow-controller/issues/575)) ([b013d49](https://github.com/reanahub/reana-workflow-controller/commit/b013d49e61b372b9ac4f8a9f1e7ceafae64295f1))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#562](https://github.com/reanahub/reana-workflow-controller/issues/562)) ([4b8f539](https://github.com/reanahub/reana-workflow-controller/commit/4b8f53909d281dcd2445833544c4107c8ebd1d81))
* [Continuous integration] **pytest:** move to PostgreSQL 14.10 ([#568](https://github.com/reanahub/reana-workflow-controller/issues/568)) ([9b6bfa0](https://github.com/reanahub/reana-workflow-controller/commit/9b6bfa0b5057d849f8667ee0642765150e2b52d9))
* [Continuous integration] **release-please:** initial configuration ([#555](https://github.com/reanahub/reana-workflow-controller/issues/555)) ([672083d](https://github.com/reanahub/reana-workflow-controller/commit/672083de4c943a1c32b0a093542919b72102b491))
* [Continuous integration] **release-please:** update version in Dockerfile/OpenAPI specs ([#558](https://github.com/reanahub/reana-workflow-controller/issues/558)) ([4be8086](https://github.com/reanahub/reana-workflow-controller/commit/4be8086874b1eb7e355a75ef0e79467b0a9db875))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#562](https://github.com/reanahub/reana-workflow-controller/issues/562)) ([c5d4982](https://github.com/reanahub/reana-workflow-controller/commit/c5d498299f8524f016f4e8c33c9ac0e90b644cb7))
* [Documentation] **authors:** complete list of contributors ([#570](https://github.com/reanahub/reana-workflow-controller/issues/570)) ([08ab9a3](https://github.com/reanahub/reana-workflow-controller/commit/08ab9a3358ee8b027a62e1a528f7e135a676b55a))

#### reana-workflow-engine-cwl [0.9.3](https://github.com/reanahub/reana-workflow-engine-cwl/compare/0.9.2...0.9.3) (2024-03-04)

* [Build] **docker:** install correct extras of reana-commons submodule ([#261](https://github.com/reanahub/reana-workflow-engine-cwl/issues/261)) ([21957fe](https://github.com/reanahub/reana-workflow-engine-cwl/commit/21957fe41921d9c557067b2773205af6385f755b))
* [Build] **docker:** non-editable submodules in "latest" mode ([#255](https://github.com/reanahub/reana-workflow-engine-cwl/issues/255)) ([a6acc88](https://github.com/reanahub/reana-workflow-engine-cwl/commit/a6acc888a36694e3306993cfc3108752b60bd1f3))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#267](https://github.com/reanahub/reana-workflow-engine-cwl/issues/267)) ([ed6a846](https://github.com/reanahub/reana-workflow-engine-cwl/commit/ed6a846eb1d8a0bf92f77906749b5853e5794114))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#267](https://github.com/reanahub/reana-workflow-engine-cwl/issues/267)) ([47155ef](https://github.com/reanahub/reana-workflow-engine-cwl/commit/47155ef95c4eb19642dd54a732402b2551973658))
* [Bug fixes] **progress:** handle stopped jobs ([#260](https://github.com/reanahub/reana-workflow-engine-cwl/issues/260)) ([bc36cb7](https://github.com/reanahub/reana-workflow-engine-cwl/commit/bc36cb7813a20fde685a40694af0732ded483d3a))
* [Code refactoring] **docs:** move from reST to Markdown ([#263](https://github.com/reanahub/reana-workflow-engine-cwl/issues/263)) ([3cf272f](https://github.com/reanahub/reana-workflow-engine-cwl/commit/3cf272f657cc3e0b329c6d159f5e476f06000f93))
* [Continuous integration] **commitlint:** addition of commit message linter ([#256](https://github.com/reanahub/reana-workflow-engine-cwl/issues/256)) ([021854e](https://github.com/reanahub/reana-workflow-engine-cwl/commit/021854e309999938cf01c31bda5ab095679e03b0))
* [Continuous integration] **commitlint:** allow release commit style ([#268](https://github.com/reanahub/reana-workflow-engine-cwl/issues/268)) ([ed7ad11](https://github.com/reanahub/reana-workflow-engine-cwl/commit/ed7ad114ccf09ab3182b4cdd49265761f44cd37b))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#262](https://github.com/reanahub/reana-workflow-engine-cwl/issues/262)) ([9a45817](https://github.com/reanahub/reana-workflow-engine-cwl/commit/9a45817075f98e04405845f0d49cbcd86ee95556))
* [Continuous integration] **release-please:** initial configuration ([#256](https://github.com/reanahub/reana-workflow-engine-cwl/issues/256)) ([bcd87d1](https://github.com/reanahub/reana-workflow-engine-cwl/commit/bcd87d1bbaa4c9b589e4025989ff880594af2b3d))
* [Continuous integration] **release-please:** update version in Dockerfile ([#259](https://github.com/reanahub/reana-workflow-engine-cwl/issues/259)) ([0961257](https://github.com/reanahub/reana-workflow-engine-cwl/commit/096125709172e6bea1510a9fd2fdcb90299fac8b))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#262](https://github.com/reanahub/reana-workflow-engine-cwl/issues/262)) ([6568b9b](https://github.com/reanahub/reana-workflow-engine-cwl/commit/6568b9b229141dd8dd2a261a833057358143590f))
* [Documentation] **authors:** complete list of contributors ([#266](https://github.com/reanahub/reana-workflow-engine-cwl/issues/266)) ([2960cd9](https://github.com/reanahub/reana-workflow-engine-cwl/commit/2960cd9c06a8e12283822ec9fbf87aba7b9b9fb5))
* [Documentation] **conformance-tests:** update CWL conformance test badges ([#264](https://github.com/reanahub/reana-workflow-engine-cwl/issues/264)) ([45afa2e](https://github.com/reanahub/reana-workflow-engine-cwl/commit/45afa2efd984fd84bbae48fde6ca663f70dd86dc))

#### reana-workflow-engine-serial [0.9.3](https://github.com/reanahub/reana-workflow-engine-serial/compare/0.9.2...0.9.3) (2024-03-04)

* [Build] **docker:** install correct extras of reana-commons submodule ([#196](https://github.com/reanahub/reana-workflow-engine-serial/issues/196)) ([b23f4df](https://github.com/reanahub/reana-workflow-engine-serial/commit/b23f4df602d80d62626e8e907181a8c710eb662f))
* [Build] **docker:** non-editable submodules in "latest" mode ([#190](https://github.com/reanahub/reana-workflow-engine-serial/issues/190)) ([03a15cf](https://github.com/reanahub/reana-workflow-engine-serial/commit/03a15cfa7973152f9923ecade412d8eab3ea80e3))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#200](https://github.com/reanahub/reana-workflow-engine-serial/issues/200)) ([ffc8aec](https://github.com/reanahub/reana-workflow-engine-serial/commit/ffc8aec739e2284f301586d47618ff6c4142643a))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#200](https://github.com/reanahub/reana-workflow-engine-serial/issues/200)) ([47c26cc](https://github.com/reanahub/reana-workflow-engine-serial/commit/47c26ccfbfdfc7419c4a6fab1d7abf95a667e4e2))
* [Bug fixes] **progress:** handle stopped jobs ([#195](https://github.com/reanahub/reana-workflow-engine-serial/issues/195)) ([a232a76](https://github.com/reanahub/reana-workflow-engine-serial/commit/a232a76627e09bfb401de4f547540c6012357986))
* [Code refactoring] **docs:** move from reST to Markdown ([#198](https://github.com/reanahub/reana-workflow-engine-serial/issues/198)) ([7507d12](https://github.com/reanahub/reana-workflow-engine-serial/commit/7507d1243af43f4621e117f4f92569f4dd7271f6))
* [Continuous integration] **commitlint:** addition of commit message linter ([#191](https://github.com/reanahub/reana-workflow-engine-serial/issues/191)) ([b7a6ef1](https://github.com/reanahub/reana-workflow-engine-serial/commit/b7a6ef18dae95efae7af791094b5ff79369705b0))
* [Continuous integration] **commitlint:** allow release commit style ([#201](https://github.com/reanahub/reana-workflow-engine-serial/issues/201)) ([b50b6d0](https://github.com/reanahub/reana-workflow-engine-serial/commit/b50b6d0398fc6d6e4c4704d3698d811b7088921d))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#197](https://github.com/reanahub/reana-workflow-engine-serial/issues/197)) ([1813ac3](https://github.com/reanahub/reana-workflow-engine-serial/commit/1813ac3a88cd8e33a59040c6bd72ed048a151654))
* [Continuous integration] **release-please:** initial configuration ([#191](https://github.com/reanahub/reana-workflow-engine-serial/issues/191)) ([d40a675](https://github.com/reanahub/reana-workflow-engine-serial/commit/d40a675cab6b6e8c7631d503358016d427bdac3c))
* [Continuous integration] **release-please:** update version in Dockerfile ([#194](https://github.com/reanahub/reana-workflow-engine-serial/issues/194)) ([52c34ec](https://github.com/reanahub/reana-workflow-engine-serial/commit/52c34ec2003fd09b8a65ef3cff61b7f9a105041e))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#197](https://github.com/reanahub/reana-workflow-engine-serial/issues/197)) ([5565b29](https://github.com/reanahub/reana-workflow-engine-serial/commit/5565b29ac7b431561af2cd43e6ed882bbdf57126))
* [Documentation] **authors:** complete list of contributors ([#199](https://github.com/reanahub/reana-workflow-engine-serial/issues/199)) ([e9b25b6](https://github.com/reanahub/reana-workflow-engine-serial/commit/e9b25b6ab37421971d02c52422ed19fce249b4ea))

#### reana-workflow-engine-snakemake [0.9.3](https://github.com/reanahub/reana-workflow-engine-snakemake/compare/0.9.2...0.9.3) (2024-03-04)

* [Build] **docker:** install correct extras of reana-commons submodule ([#79](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/79)) ([fd9b88a](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/fd9b88a857ba016343d956e42a49b6fbc906f068))
* [Build] **docker:** non-editable submodules in "latest" mode ([#73](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/73)) ([c3595c2](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/c3595c297e90f74a9215fd76c6d6b5f69d640440))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#85](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/85)) ([66e81e2](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/66e81e2148ad4ba72099a90dbb556454df3cfc99))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#85](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/85)) ([d07f91f](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/d07f91f6f725050c681c66ec920727f26db3fdbf))
* [Features] **config:** get max number of parallel jobs from env vars ([#84](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/84)) ([69cfad4](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/69cfad460b240e5dbafea42137d891d6fea607a5))
* [Features] **executor:** upgrade to Snakemake v7.32.4 ([#81](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/81)) ([4a3f359](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/4a3f3592c8dd3f323e81850f5bdfae45ea893825))
* [Bug fixes] **progress:** handle stopped jobs ([#78](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/78)) ([4829d80](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/4829d80a5e03ab5788fb6646bd792a7345abe14a))
* [Code refactoring] **docs:** move from reST to Markdown ([#82](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/82)) ([31de94f](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/31de94f79b1955328961d506ce9d8d4efbe7227f))
* [Continuous integration] **commitlint:** addition of commit message linter ([#74](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/74)) ([145b7e7](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/145b7e716a784c340e2ecdca5619b3ed97325b1b))
* [Continuous integration] **commitlint:** allow release commit style ([#86](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/86)) ([fd032db](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/fd032db1605ac1a295a0eac5c32799707d78cd6b))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#80](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/80)) ([b677913](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/b677913aef2df090103d461bc71dc2cde42b4212))
* [Continuous integration] **release-please:** initial configuration ([#74](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/74)) ([9b16bd0](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/9b16bd052903be4a8c567b2e71f7b56a601982b4))
* [Continuous integration] **release-please:** update version in Dockerfile ([#77](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/77)) ([3c35a67](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/3c35a67db7c181e23f28fda6152f40c8251f9b74))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#80](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/80)) ([ad15c0d](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/ad15c0d0e2020fd874a9eed5c4b36e320129b9eb))
* [Documentation] **authors:** complete list of contributors ([#83](https://github.com/reanahub/reana-workflow-engine-snakemake/issues/83)) ([4782678](https://github.com/reanahub/reana-workflow-engine-snakemake/commit/478267864a20da6ab4d7f99be5592fcf19a20ca1))

#### reana-workflow-engine-yadage [0.9.4](https://github.com/reanahub/reana-workflow-engine-yadage/compare/0.9.3...0.9.4) (2024-03-04)

* [Build] **docker:** install correct extras of reana-commons submodule ([#256](https://github.com/reanahub/reana-workflow-engine-yadage/issues/256)) ([8b4caf0](https://github.com/reanahub/reana-workflow-engine-yadage/commit/8b4caf033a765d2db77942a94a58807ac2230ca7))
* [Build] **docker:** non-editable submodules in "latest" mode ([#249](https://github.com/reanahub/reana-workflow-engine-yadage/issues/249)) ([a57716a](https://github.com/reanahub/reana-workflow-engine-yadage/commit/a57716a5d7ca6c453f3ed6b977226e47139a9ead))
* [Build] **python:** bump all required packages as of 2024-03-04 ([#261](https://github.com/reanahub/reana-workflow-engine-yadage/issues/261)) ([2a02e19](https://github.com/reanahub/reana-workflow-engine-yadage/commit/2a02e19bbf1a3c8b29f8185e4946d382aa8f27e5))
* [Build] **python:** bump shared REANA packages as of 2024-03-04 ([#261](https://github.com/reanahub/reana-workflow-engine-yadage/issues/261)) ([493aee1](https://github.com/reanahub/reana-workflow-engine-yadage/commit/493aee14c1224d5d961c792cc12d21bff314b007))
* [Bug fixes] **progress:** correctly handle running and stopped jobs ([#258](https://github.com/reanahub/reana-workflow-engine-yadage/issues/258)) ([56ef6a4](https://github.com/reanahub/reana-workflow-engine-yadage/commit/56ef6a4e434d82d8cfb9916bcfa84a0219bc2e03))
* [Code refactoring] **docs:** move from reST to Markdown ([#259](https://github.com/reanahub/reana-workflow-engine-yadage/issues/259)) ([37f05e6](https://github.com/reanahub/reana-workflow-engine-yadage/commit/37f05e6f864c33b721f7926f60d6f68f9d2f841a))
* [Continuous integration] **commitlint:** addition of commit message linter ([#251](https://github.com/reanahub/reana-workflow-engine-yadage/issues/251)) ([f180e21](https://github.com/reanahub/reana-workflow-engine-yadage/commit/f180e211438df74e23b5f538710d08afb92ae6b2))
* [Continuous integration] **commitlint:** allow release commit style ([#262](https://github.com/reanahub/reana-workflow-engine-yadage/issues/262)) ([1b8b6b8](https://github.com/reanahub/reana-workflow-engine-yadage/commit/1b8b6b87782c4ea006d6bd5ca5b3f2e1bb721287))
* [Continuous integration] **commitlint:** check for the presence of concrete PR number ([#257](https://github.com/reanahub/reana-workflow-engine-yadage/issues/257)) ([9ddb488](https://github.com/reanahub/reana-workflow-engine-yadage/commit/9ddb4885fbc008c25394adde08dd94411217f5fe))
* [Continuous integration] **release-please:** initial configuration ([#251](https://github.com/reanahub/reana-workflow-engine-yadage/issues/251)) ([dc4fa7a](https://github.com/reanahub/reana-workflow-engine-yadage/commit/dc4fa7a741af36b1fc1968eba18a98597ace26c9))
* [Continuous integration] **release-please:** update version in Dockerfile ([#254](https://github.com/reanahub/reana-workflow-engine-yadage/issues/254)) ([8f18751](https://github.com/reanahub/reana-workflow-engine-yadage/commit/8f18751696f0ebbf5c0d08b08d9c3e58ee3e3897))
* [Continuous integration] **shellcheck:** fix exit code propagation ([#257](https://github.com/reanahub/reana-workflow-engine-yadage/issues/257)) ([8831d9e](https://github.com/reanahub/reana-workflow-engine-yadage/commit/8831d9e319545889b6e4ce1a589e140bb2fa2275))
* [Documentation] **authors:** complete list of contributors ([#260](https://github.com/reanahub/reana-workflow-engine-yadage/issues/260)) ([68f97a0](https://github.com/reanahub/reana-workflow-engine-yadage/commit/68f97a0aff07b16e2707423185925c8d6d22c33b))

## 0.9.2 (2023-12-19)

* Users:

  * Adds web interface form allowing to generate launcher URL for any user-provided public analysis, as well as the Markdown snippet for the corresponding Launch-on-REANA badge.
  * Adds web interface option to delete all the runs of a workflow.
  * Changes the Launch-on-REANA web interface page to improve how workflow parameters are shown by displaying them inside a table.
  * Changes CVMFS support to allow users to automatically mount any available repository.
  * Changes the REANA specification schema to use the `draft-07` version of the JSON Schema specification.
  * Changes `reana-client validate` command to show detailed errors when the specification file is not a valid YAML file.
  * Changes validation of REANA specification to make the `environment` property mandatory for the steps of serial workflows.
  * Changes validation of REANA specification to raise a warning for unexpected properties for the steps of serial workflows.
  * Changes validation of REANA specification to report improved validation warnings which also indicate where unexpected properties are located in the file.
  * Changes workflow restarts to allow for more than nine restarts of the same workflows.
  * Changes workflow scheduler logging behaviour to also report the main reason behind scheduling errors to the users.
  * Fixes `reana-client list` command to accept case-insensitive column names when sorting the returned workflow runs via the `--sort` option.
  * Fixes `reana-client run` wrapper command for workflows that do not contain `inputs` clause in their specification.
  * Fixes `reana-client`'s `create_workflow_from_json` API function to always load and send the workflow specification to the server.
  * Fixes creation of image thumbnails for output files in Snakemake HTML execution reports.

* Administrators:

  * Changes several database index definitions in order to improve performance of most common database queries.
  * Changes the names of database table, column, index and key constraints in order to follow the SQLAlchemy upstream naming conventions everywhere.
  * Changes the `Workflow` table to replace the `run_number` column with two new columns `run_number_major` and `run_number_minor` in order to allow for more than nine restarts of user workflows.
  * Changes CVMFS support to allow users to automatically mount any available repository, thanks to CVMFS CSI v2.
  * Fixes the mounting of CVMFS volumes for the REANA deployments that use non-default Kubernetes namespace.
  * Fixes container image building of cluster components for the arm64 architecture.
  * Fixes job monitoring in cases when job creation fails, for example when it is not possible to successfully mount volumes.
  * Fixes job status consumer exception while attempting to fetch workflow engine logs for workflows that could not have been successfully scheduled.
  * Fixes the creation of Kubernetes jobs by retrying in case of error and by correctly handling the error after reaching the retry limit.

* Developers:

  * Adds automated multi-platform container image building of cluster components for amd64 and arm64 architectures.
  * Adds new `--image-name` option to the `reana-dev docker-push` command to customise the name of the docker image to publish.
  * Adds new `--platform` option to the `reana-dev docker-build` and `reana-dev release-docker` commands to build and publish multi-platform images.
  * Adds new `--registry` option to the `reana-dev docker-push` and `reana-dev release-docker` commands to specify the registry where the built docker images should be pushed to.
  * Adds new `--tags-only` option to the `reana-dev release-docker` command to only print the final docker image names, without pushing the images to the registry.
  * Adds new `reana-dev git-create-release-branch` command to create a new Git branch for a new release.
  * Adds new `reana-dev git-upgrade-requirements` command to upgrade the `requirements.txt` file before a new release.
  * Changes `reana-dev git-fork` and `reana-dev git-create-pr` to use the `gh` CLI client instead of `hub`.
  * Changes `reana-dev python-run-tests` command to allow excluding certain Python components.
  * Changes `reana-dev python-run-tests` command to allow execution of selected pytests only by passing over `PYTEST_ADDOPTS` environment variable.
  * Changes validation of REANA specification to expose functions for loading workflow input parameters and workflow specifications.
  * Changes version of `reana-ui` Node.js Docker image from 16 to 18.
  * Changes the workflow deletion endpoint to return a different and more appropriate message when deleting all the runs of a workflow.
  * Changes the workflow list endpoint on how pagination is performed in order to avoid counting twice the total number of records.
  * Fixes `reana-dev python-run-tests` command to create Python-3.8 based virtual environments to use the same version as container images.

## 0.9.1 (2023-09-27)

* Users:

  * Adds support for Python 3.12.
  * Adds support for previewing PDF files present in a workflow's workspace.
  * Adds support for previewing ROOT files present in a workflow's workspace.
  * Adds support for signing-in with a custom third-party Keycloak instance.
  * Adds a new menu item to the workflow actions popup to allow stopping running workflows.
  * Adds `prune` command to delete all intermediate files of a given workflow. Use with care.
  * Changes the deletion of a workflow to automatically delete an open interactive session attached to its workspace.
  * Changes the workflow deletion message to clarify that attached interactive sessions are also closed when a workflow is deleted.
  * Changes the workflow progress bar to always display it as completed for finished workflows.
  * Changes the interactive session notification to also report that the session will be closed after a specified number of days of inactivity.
  * Changes the workflow-details page to make it possible to scroll through the list of workflow steps in the job logs section.
  * Changes the workflow-details page to not automatically refresh the selected job when viewing the related logs, but keeping the user-selected one active.
  * Changes the page titles to conform to the same sentence case style.
  * Changes the launcher page to show warnings when validating the REANA specification file of the workflow to be launched.
  * Changes `open` command to inform user about the auto-closure of interactive sessions after a certain inactivity timeout.
  * Changes `validate` command to display non-critical validation warnings when checking the REANA specification file.
  * Changes Rucio authentication helper to allow users to override the Rucio server and authentication hosts independently of VO name.
  * Fixes job status inconsistency when stopping a workflow by setting the job statuses to `stopped` for any running jobs.
  * Fixes calculation of workflow runtime durations for stopped workflows.
  * Fixes `list` command to correctly list workflows when sorting them by their run number or by the size of their workspace.
  * Fixes `du` command help message typo.
  * Fixes `validation --environments` command to correctly handle fully-qualified image names.
  * Fixes deletion of failed jobs not being performed when Kerberos is enabled.
  * Fixes job monitoring to consider OOM-killed jobs as failed.
  * Fixes detection of default Rucio server and authentication host for ATLAS VO.
  * Fixes the reported total number of jobs for restarted workflows by excluding cached jobs that were simply reused from previous runs in the workspace and not really executed by Snakemake.
  * Fixes an issue where Snakemake workflows could get stuck waiting for already-finished jobs.

* Administrators:

  * Adds support for Kubernetes clusters 1.26, 1.27, 1.28.
  * Adds new configuration option `components.reana_ui.launcher_examples` to customise the demo examples that are shown in the launch page in the REANA UI.
  * Adds new configuration option `interactive_sessions.maximum_inactivity_period` to set a limit in days for the maximum inactivity period of interactive sessions after which they will be closed.
  * Adds new configuration option `interactive_sessions.cronjob_schedule` to set how often interactive session cleanup should be performed.
  * Adds new configuration option `ingress.extra` to define extra Ingress resources, in order to support redirecting HTTP requests to HTTPS with traefik v2 version.
  * Adds new configuration option `ingress.tls.hosts` to define hosts that are present in the TLS certificate, in order to support cert-manager's automatic creation of certificates.
  * Adds new configuration option `notifications.email_config.smtp_ssl` to use SSL when connecting to the SMTP email server.
  * Adds new configuration option `notifications.email_config.smtp_starttls` to use the STARTTLS command to enable encryption after connecting to the SMTP email server.
  * Adds new configuration option `components.reana_ui.file_preview_size_limit` to set the maximum file size that can be previewed in the web interface.
  * Adds new configuration options `login` and `secrets.login` for configuring Keycloak SSO login with third-party authentication services.
  * Adds new `interactive-session-cleanup` command that can be used by REANA administrators to close interactive sessions that are inactive for more than the specified number of days.
  * Adds progress meter to the logs of the periodic quota updater.
  * Adds the content of the `secrets.gitlab.REANA_GITLAB_HOST` configuration option to the list of GitLab instances from which it is possible to launch a workflow.
  * Changes uWSGI configuration to increase buffer size, add vacuum option, etc.
  * Changes CPU and disk quota calculations to improve the performance of periodic quota updater.
  * Changes the system status report to simplify and clarify the disk usage summary.
  * Changes `check-workflows` command to also check the presence of workspaces on the shared volume.
  * Changes `check-workflows` command to not show in-sync runs by default. If needed, they can be shown using the new `--show-all` option.
  * Changes `reana-admin` command options to require the passing of `--admin-access-token` argument more globally.
  * Changes the k8s specification for interactive session pods to include labels for improved subset selection of objects.
  * Changes the k8s specification for interactive session ingress resource to include annotations.
  * Changes nginx configuration to save bandwidth by serving gzip-compressed static files.
  * Changes HTCondor to version 9.0.17 (LTS).
  * Fixes uWSGI memory consumption on systems with very high allowed number of open files.
  * Fixes cronjob failures due to database connection issues when REANA is deployed with non-default namespace or prefix.
  * Fixes `ingress.enabled` option to correctly enable or disable the creation of Ingresses.
  * Fixes graceful shutdown for reana-server and reana-workflow-controller.
  * Fixes the workflow priority calculation to avoid workflows stuck in the `queued` status when the number of allowed concurrent workflow is set to zero.
  * Fixes GitLab integration to automatically redirect the user to the correct URL when the access request is accepted.
  * Fixes authentication flow to correctly deny access to past revoked tokens in case the same user has also other new active tokens.
  * Fixes email templates to show the correct `kubectl` commands when REANA is deployed inside a non-default namespace or with a custom component name prefix.
  * Fixes email sender for system emails to `notifications.email_config.sender` Helm value.
  * Fixes email receiver for token request emails to use `notifications.email_config.receiver` Helm value.
  * Fixes `quota-set-default-limits` command to propagate default quota limits to all users without custom quota limit values.
  * Fixes job status consumer to correctly rollback the database transaction when an error occurs.
  * Fixes intermittent Slurm connection issues by DNS-resolving the Slurm head node IPv4 address before establishing connections.
  * Fixes Slurm command generation issues when using fully-qualified image names.
  * Fixes high memory usage of RabbitMQ by limiting the maximum number of open file descriptors.
  * Removes support for Kubernetes version prior to 1.21.

* Developers:

  * Adds new `prune_workspace` endpoint to allow users to delete all the files of a workflow, specifying whether to also delete the inputs and/or the outputs.
  * Adds the timestamp of when the workflow was stopped (`run_stopped_at`) to the workflow list and the workflow status endpoints.
  * Adds unique error messages to Kubernetes job monitor to more easily identify source of problems.
  * Adds new `--parallel` option to `docker-build`, `cluster-build` and `run-ci` to build multiple docker images in parallel.
  * Changes `launch` endpoint to also include the warnings of the validation of the workflow specification.
  * Changes OpenAPI specification of the `info` endpoint to return the maximum inactivity time before automatic closure of interactive sessions.
  * Changes `apispec` dependency version in order to be compatible with `PyYAML` v6.
  * Changes Paramiko to version 3.0.0.
  * Changes remote storage file support for Snakemake workflows to use XRootD 5.6.0.
  * Fixes `cluster-deploy`, `cluster-undeploy` and `client-setup-environment` commands when using custom instance name or kubernetes namespace.
  * Fixes the `git-tag` command to display the component name.
  * Fixes container image names to be Podman-compatible.
  * Fixes location of HTCondor build dependencies.

## 0.9.0 (2023-01-26)

* Users:

  * Adds support for Rucio authentication for workflow jobs.
  * Adds support for Kerberos authentication for workflow orchestration.
  * Adds support for specifying `slurm_partition` and `slurm_time` for Slurm compute backend jobs.
  * Adds support for XRootD remote file locations in Snakemake workflow specification definitions.
  * Adds support for Python 3.11.
  * Adds Launch on REANA page allowing the submission of workflows via badge-clicking.
  * Adds notifications to inform users when critical levels of quota usage is reached.
  * Adds 404 Not Found error page.
  * Adds tab titles to all the pages.
  * Adds the `REANA_WORKSPACE` environment variable to jupyter notebooks and terminals.
  * Adds option to sort workflows by most disk and cpu quota usage to the workflow list endpoint.
  * Adds support for specifying and listing workspace file retention rules.
  * Adds support for `.gitignore` and `.reanaignore` to specify files that should not be uploaded to REANA.
  * Adds `retention-rules-list` command to list the retention rules of a workflow.
  * Changes REANA specification to allow specifying `retention_days` for the workflow.
  * Changes default Slurm partition to `inf-short`.
  * Changes GitLab integration to also retrieve user's projects that are in groups and subgroups.
  * Changes the workflow-details page to show the logs of the workflow engine.
  * Changes the workflow-details page to show file sizes in a human-readable format.
  * Changes the workflow-details page to show the workspace's retention rules.
  * Changes the workflow-details page to show the duration of the workflow's jobs.
  * Changes the workflow-details page to display a label of the workflow launcher URL remote origin.
  * Changes the workflow-details page to periodically refresh the content of the page.
  * Changes the workflow-details page to refresh after the deletion of a workflow.
  * Changes the workflow-list page to add a way to hide deleted workflows.
  * Changes the workflow-list page to add new workflows sorting options by most used disk and cpu quota.
  * Changes the deletion of a workflow to always clean up the workspace and to update the user disk quota usage.
  * Changes the CWD of jupyter's terminals to the directory of the workflow's workspace.
  * Changes percentage ranges used to calculate the health status of user resource quota usage.
  * Changes `create` and `restart` commands to always upload the REANA specification file.
  * Changes `delete` command to always delete the workflow's workspace.
  * Changes `delete_workflow` Python API function to always delete the workflow's workspace.
  * Changes `download` command to add the possibility to write files to the standard output via `-o -` option.
  * Changes `list` command to hide deleted workflows by default.
  * Changes `list` command to allow displaying deleted workflows via `--all` and `--show-deleted-runs` options.
  * Changes `list` and `status` commands to allow displaying the duration of workflows with the `--include-duration` option.
  * Changes `mv` command to allow moving files while a workflow is running.
  * Changes `upload` command to prevent uploading symlinks.
  * Changes `validation --environment` command to use Docker registry v2 APIs to check that a Docker image exists in DockerHub.
  * Fixes `list` command to highlight the workflow specified in `REANA_WORKON` correctly.
  * Fixes `secrets-delete` command error message when deleting non existing secrets.
  * Fixes `start` command to report failed workflows as errors.
  * Fixes `start` and `run` commands to correctly follow the execution of the workflow until termination.
  * Fixes `status` command to respect output format provided by the `--format` option.
  * Fixes `upload` command to report when input directories are listed under the `files` section in the REANA specification file and vice versa.
  * Fixes `validate --environment` command to detect illegal whitespace characters in Docker image names.
  * Fixes Kerberos authentication for long-running workflows by renewing the Kerberos ticket periodically.
  * Fixes status reporting for failed CWL and Snakemake jobs that were incorrectly considered successful.
  * Fixes redirection chain for non-signed-in CERN SSO users to access the desired target page after sign-in.
  * Fixes the ordering by size of the files showed in the `Workspace` tab of the workflow-details page.
  * Fixes CERN OIDC authentication to possibly allow eduGAIN and social login users.
  * Fixes wrong numbering of restarted workflows by limiting the number of times a workflow can be restarted to nine.

* Administrators:

  * Adds new configuration environment variable `reana_server.environment.REANA_SCHEDULER_REQUEUE_COUNT` to set workflow requeue count in case of scheduling errors or busy cluster situations.
  * Adds "infinity" option to `REANA_SCHEDULER_REQUEUE_COUNT` to disable requeue count.
  * Adds support for Kubernetes clusters 1.22, 1.23, 1.24, 1.25.
  * Adds new configuration option `workspaces.retention_rules.maximum_period` to set a default period for workspace retention rules.
  * Adds new configuration option `workspaces.retention_rules.cronjob_schedule` to set how often pending retention rules should be applied.
  * Adds configuration environment variable `reana_server.environment.REANA_RATELIMIT_SLOW` to limit API requests to some protected endpoints e.g launch workflow.
  * Adds configuration environment variable `reana_server.environment.REANA_WORKFLOW_SCHEDULING_READINESS_CHECK_LEVEL` to define checks that are performed to assess whether the cluster is ready to start new workflows.
  * Adds new configuration option `ingress.tls.self_signed_cert` to enable the generation of a self-signed TLS certificate.
  * Adds new configuration option `ingress.tls.secret_name` to specify the name of the Kubernetes secret containing the TLS certificate to be used.
  * Adds support for configuring an additional volume to be used by the database and the message broker.
  * Adds new configuration option `maintenance.enabled` to scale down the cluster for maintenance.
  * Adds support for Unicode characters inside email body.
  * Adds `queue-consume` command that can be used by REANA administrators to remove specific messages from the queue.
  * Adds `retention-rules-apply` command that can be used by REANA administrators to apply pending retention rules.
  * Adds `retention-rules-extend` command that can be used by REANA administrators to extend the duration of active retentions rules.
  * Adds `check-workflows` command that can be used by REANA administrators to check for out-of-sync workflows and interactive sessions.
  * Changes configuration option `quota.workflow_termination_update_policy` to deactivate workflow termination accounting by default.
  * Changes Helm template to use PostgreSQL 12.13 version.
  * Changes the base image for most of the components to Ubuntu 20.04 LTS and reduces final Docker image size by removing build-time dependencies.
  * Changes `reana-auth-vomsproxy` sidecar to the latest stable version to support client-side proxy file generation technique and ESCAPE VOMS.
  * Changes OAuth configuration to enable the new CERN SSO.
  * Changes job status consumer to improve logging for not-alive workflows.
  * Changes the deployment of interactive sessions to improve security by not automounting the Kubernetes service account token.
  * Changes the deployment of job-controller to avoid unnecessarily mounting the database's directory.
  * Changes the announcements to support limited HTML markup.
  * Changes REANA specification loading functionality to allow specifying different working directories.
  * Changes global setting of maximum number of parallel jobs to 300 for Snakemake workflow engine.
  * Fixes job status consumer by discarding invalid job IDs.
  * Fixes GitLab integration error reporting in case user exceeds CPU or Disk quota usage limits.
  * Fixes issue when irregular number formats are passed to `REANA_SCHEDULER_REQUEUE_COUNT` configuration environment variable.
  * Fixes quota updater to reduce memory usage.
  * Fixes conversion of possibly-negative resource usage values to human-readable formats.
  * Fixes disk quota updater to prevent setting negative disk quota usage values.
  * Removes support for Kubernetes version prior to 1.19.

* Developers:

  * Adds OpenAPI specification support for `launch` endpoint that allows running workflows from remote sources.
  * Adds OpenAPI specification support for `get_workflow_retention_rules` endpoint that allows to retrieve the workspace file retention rules of a workflow.
  * Adds the remote origin of workflows submitted via Launch-on-REANA (`launcher_url`) to the workflow list endpoint.
  * Adds common utility functions for managing workspace files to `reana-commons`.
  * Changes default consumer prefetch count to handle 10 messages instead of 200 in order to reduce the probability of 406 PRECONDITION errors on message acknowledgement.
  * Changes `git-upgrade-shared-modules` to generate the correct upper-bound in `setup.py`.
  * Changes REANA specification loading and validation functionalities by porting some of the logic to `reana-commons`.
  * Changes OpenAPI specification to include missing response schema elements.
  * Changes the Kubernetes Python client to use the `networking/v1` API.
  * Changes the deployment of interactive sessions to use `networking/v1` Kubernetes API.
  * Changes to Flask v2.
  * Changes `/api/info` endpoint to also include the kubernetes maximum memory limit, the kubernetes default memory limit and the maximum workspace retention period.
  * Changes `start_workflow` endpoint to validate the REANA specification of the workflow.
  * Changes `create_workflow` endpoint to populate workspace retention rules for the workflow.
  * Changes `start_workflow` endpoint to disallow restarting a workflow when retention rules are pending.
  * Changes API rate limiter error messages to be more verbose.
  * Changes workflow scheduler to allow defining the checks needed to assess whether the cluster can start new workflows.
  * Changes workflow list endpoint to add the possibility to filter by workflow ID.
  * Changes the `move_files` endpoint to allow moving files while a workflow is running.
  * Changes the k8s specification of interactive sessions' pods to remove the environment variables used for service discovery.
  * Changes GitLab integration to use `reana` as pipeline name instead of `default` when setting status of a commit.
  * Changes the loading of Snakemake specifications to preserve the current working directory.
  * Changes the Invenio dependencies to the latest versions.
  * Fixes the submission of jobs by stripping potential leading and trailing whitespaces in Docker image names.
  * Fixes `fetchWorkflow` action to fetch a specific workflow instead of the entire user workflow list. (reana-ui)
  * Fixes the download of files by changing the default MIME type to `application/octet-stream`.
  * Fixes the workflow list endpoint to correctly parse the boolean parameters `include_progress`, `include_workspace_size` and `include_retention_rules`.

## 0.8.1 (2022-02-15)

* Users:

  * Adds support for specifying `kubernetes_job_timeout` for Kubernetes compute backend jobs.
  * Adds Kubernetes job memory limits validation before accepting workflows for execution.
  * Adds support for HTML preview of workspace files in the web user interface.
  * Adds an option to search for concrete file names in the workflow's workspace web user interface page.
  * Changes the Cluster Health web interface page to display the cluster status information based on resource availability rather than only usage.
  * Changes `info` command to include the list of supported compute backends.
  * Fixes workflow stuck in pending status due to early Yadage failures.
  * Fixes formatting of error messages and sets appropriate exit status codes.

* Administrators:

  * Adds new configuration option to set default job timeout value for the Kubernetes compute backend jobs (`kubernetes_jobs_timeout_limit`).
  * Adds new configuration option to set maximum job timeout that users can assign to their jobs for the Kubernetes compute backend (`kubernetes_jobs_max_user_timeout_limit`).
  * Adds new configuration option `compute_backends` to specify the supported list of compute backends for validation purposes.
  * Adds new configuration option `reana_server.uwsgi.log_all` to toggle the logging of all the HTTP requests.
  * Adds new configuration options `reana_server.uwsgi.log_4xx` and `reana_server.uwsgi.log_5xx` to only log HTTP error requests, i.e. HTTP requests with status code 4XX and 5XX. To make this configuration effective `reana_server.uwsgi.log_all` must be `false`.
  * Adds new configuration options `node_label_infrastructuremq` and `node_label_infrastructuredb` to have the possibility to run the Message Broker and the Database pods in specific nodes.
  * Changes uWSGI configuration to log all HTTP requests in REANA-Server by default.
  * Changes `quota.disk_update` to `quota.periodic_update_policy` to also update the CPU quota. Keeps `quota.disk_update` for backward compatibility.
  * Changes the name of configuration option `quota.termination_update_policy` to `quota.workflow_termination_update_policy`. Keeps `quota.termination_update_policy` for backward compatibility.

* Developers:

  * Adds workflow name validation to the `create_workflow` endpoint, restricting special characters like dots.
  * Changes `/api/info` endpoint to return a list of supported compute backends.
  * Changes `/api/status` endpoint to calculate the cluster health status based on the availability instead of the usage.
  * Changes the way of determining Snakemake job statuses, polling the Job Controller API instead of checking local files.

## 0.8.0 (2021-11-30)

* Users:

  * Adds support for running and validating Snakemake workflows.
  * Adds support for `outputs.directories` in `reana.yaml` allowing to easily download output directories.
  * Adds new command `quota-show` to retrieve information about total CPU and Disk usage and quota limits.
  * Adds new command `info` that retrieves general information about the cluster, such as available workspace path settings.
  * Changes `validate` command to add the possibility to check the workflow against server capabilities such as desired workspace path via `--server-capabilities` option.
  * Changes `list` command to add the possibility to filter by workflow status and search by workflow name via `--filter` option.
  * Changes `list` command to add the possibility to filter and display all the runs of a given workflow via `-w` option.
  * Changes `list` command to stop including workflow progress and workspace size by default. Please use new options `--include-progress` and `--include-workspace-size` to show this information.
  * Changes `list --sessions` command to display the status of interactive sessions.
  * Changes `logs` command to display also the start and finish times of individual jobs.
  * Changes `ls` command to add the possibility to filter by file name, size and last-modified values via `--filter` option.
  * Changes `du` command to add the possibility filter by file name and size via `--filter` option.
  * Changes `delete` command to prevent hard-deletion of workflows.
  * Changes Yadage workflow specification loading to be done in `reana-commons`.
  * Changes CWL workflow engine to `cwltool` version `3.1.20210628163208`.
  * Removes support for Python 2.7. Please use Python 3.6 or higher from now on.

* Administrators:

  * Adds new configuration options `node_label_runtimebatch`, `node_label_runtimejobs`, `node_label_runtimesessions` allowing to set cluster node labels for splitting runtime workload into dedicated workflow batch nodes, workflow job nodes and interactive session nodes.
  * Adds new configuration option `workspaces.paths` allowing to set a dictionary of available workspace paths to pairs of `cluster_node_path:cluster_pod_mountpath` for mounting directories from cluster nodes.
  * Adds new configuration option `quota.enabled` to enable or disable CPU and Disk quota accounting for users.
  * Adds new configuration option `quota.termination_update_policy` to select the quota resources such as CPU and Disk for which the quota usage will be calculated immediately at the workflow termination time.
  * Adds new periodic cron job to update Disk quotas nightly. Useful if the `quota.termination_update_policy` does not include Disk quota resource.
  * Adds configuration environment variable `reana_server.environment.REANA_WORKFLOW_SCHEDULING_POLICY` allowing to set workflow scheduling policy (first-in first-out, user-balanced and workflow-complexity balanced).
  * Adds configuration environment variables `reana_server.environment.REANA_RATELIMIT_GUEST_USER`, `reana_server.environment.REANA_RATELIMIT_AUTHENTICATED_USER` allowing to set REST API rate limit values.
  * Adds configuration environment variable `reana_server.environment.REANA_SCHEDULER_REQUEUE_SLEEP` to set a time to wait between processing queued workflows.
  * Adds configuration environment variable `reana_workflow_controller.environment.REANA_JOB_STATUS_CONSUMER_PREFETCH_COUNT` allowing to set a prefetch count for the job status consumer.
  * Adds support for Kubernetes 1.21 version clusters.
  * Adds default `kubernetes_memory_limit` value (4 GiB) that will be used for all user jobs unless they specify otherwise.
  * Changes Helm template to use PostgreSQL 12.8 version.
  * Changes Helm template for `reana-db` component to allow 300 maximum number of database connections by default.
  * Fixes email validation procedure during `create-admin-user` command to recognize more permissive email address formats.

* Developers:

  * Changes `git-*` commands to add the possibility of excluding certain components via the `--exclude-components` option.
  * Changes `git-create-release-commit` command to bump all version files in a component.
  * Changes `git-log` command to show diff patch or to pass any wanted argument.
  * Changes `helm-upgrade-components` command to also upgrade the image tags in `prefetch-images.sh` script.

## 0.7.4 (2021-07-07)

* Users:

  * Adds support for file listing wildcard matching patterns to `ls` command.
  * Adds support for directory download and wildcard matching patterns to `download` command.
  * Adds support for specifying `kubernetes_memory_limit` for Kubernetes compute backend jobs for CWL, Serial and Yadage workflows.
  * Changes `list` command to include deleted workflows by default.
  * Changes `validate` command to warn about incorrectly used workflow parameters for each step.
  * Changes `validate` command to display more granular workflow validation output.
  * Fixes workflow step job command formatting bug for CWL workflows on HTCondor compute backend.
  * Fixes `validate` command output for verifying environment image UID values.
  * Fixes `upload_to_server()` Python API function to silently skip uploading in case of none-like inputs.
  * Fixes `validate` command for environment image validation to not test repetitively the same image found in different steps.

* Administrators:

  * Adds support for Kubernetes 1.21.
  * Adds configuration environment variable to set default job memory limits for the Kubernetes compute backend (`REANA_KUBERNETES_JOBS_MEMORY_LIMIT`).
  * Adds configuration environment variable to set maximum custom memory limits that users can assign to their jobs for the Kubernetes compute backend (`REANA_KUBERNETES_JOBS_MAX_USER_MEMORY_LIMIT`).
  * Changes HTCondor compute backend to 8.9.11 and `myschedd` package and configuration to latest versions.
  * Fixes Kubernetes job log capture to include information about failures caused by external factors such as out-of-memory situations (`OOMKilled`).

* Developers:

  * Adds new functions to serialise/deserialise job commands between REANA components.
  * Changes client dependencies to unpin six so that client may be installed in more contexts.
  * Changes cluster dependencies to remove click and pins several dependencies.
  * Changes `reana_ready()` function location to REANA-Server.

## 0.7.3 (2021-03-24)

* Users:

  * Adds `reana-client validate` options to detect possible issues with workflow input parameters and environment images.
  * Fixes problem with failed jobs being reported as still running in case of network problems.
  * Fixes job command encoding issues when dispatching jobs to HTCondor and Slurm backends.

* Administrators:

  * Adds new configuration to toggle Kubernetes user jobs clean up.
    : (`REANA_RUNTIME_KUBERNETES_KEEP_ALIVE_JOBS_WITH_STATUSES` in `components.reana_workflow_controller.environment`)
  * Improves platform resilience.

* Developers:

  * Adds new command-line options to `reana-dev run-example` command allowing full parallel asynchronous execution of demo examples.
  * Adds default configuration for developer deployment mode to keep failed workflow and job pods for easier debugging.
  * Changes job status consumer communications to improve overall platform resilience.

## 0.7.2 (2021-02-04)

* Administrators:

  * Adds support for deployments on Kubernetes 1.20 clusters.
  * Adds deployment option to disable user email confirmation step after sign-up. (`REANA_USER_EMAIL_CONFIRMATION` in `components.reana_server.environment`)
  * Adds deployment option to disable user sign-up feature completely. (`components.reana_ui.hide_signup`)
  * Adds deployment option to display CERN Privacy Notice for CERN deployments. (`components.reana_ui.cern_ropo`)

* Developers:

  * Adds support for Python 3.9.
  * Fixes minor code warnings.
  * Changes CI system to include Python flake8 and Dockerfile hadolint checkers.

## 0.7.1 (2020-11-10)

* Users:

  * Adds support for specifying `htcondor_max_runtime` and `htcondor_accounting_group` for HTCondor compute backend jobs.
  * Fixes restarting of Yadage and CWL workflows.
  * Fixes REANA \<-> GitLab synchronisation for projects having additional external webhooks.
  * Changes `ping` command output to include REANA client and server version information.

* Developers:

  * Fixes conflicting `kombu` installation requirements by requiring Celery version 4.
  * Changes `/api/you` endpoint to include REANA server version information.
  * Changes continuous integration platform from Travis CI to GitHub Actions.

## 0.7.0 (2020-10-21)

* Users:

  * Adds new `restart` command to restart previously run or failed workflows.
  * Adds option to `logs` command to filter job logs according to compute backend, docker image, job status and step name.
  * Adds option to specify operational options in the `reana.yaml` of the workflow.
  * Adds option to specify unpacked Docker images as workflow step requirement.
  * Adds option to specify Kubernetes UID for jobs.
  * Adds support for VOMS proxy as a new authentication method.
  * Adds support for pulling private Docker images.
  * Adds pagination on the workflow list and workflow detailed web interface pages.
  * Adds user profile page to the web interface.
  * Adds page refresh button to workflow detailed page.
  * Adds local user web forms for sign-in and sign-up functionalities for local deployments.
  * Fixes user experience by preventing dots as part of the workflow name to avoid confusion with restart runs.
  * Fixes workflow specification display to show runtime parameters.
  * Fixes file preview functionality experience to allow/disallow certain file formats.
  * Changes Yadage workflow engine to version 0.20.1.
  * Changes CERN HTCondor compute backend to use the new `myschedd` connection library.
  * Changes CERN Slurm compute backend to improve job status detection.
  * Changes documentation to move large parts to [docs.reana.io](http://docs.reana.io).
  * Changes `du` command output format.
  * Changes `logs` command to enhance formatting using marks and colours.
  * Changes `ping` command to perform user access token validation.
  * Changes `diff` command to improve output formatting.
  * Changes defaults to accept both `reana.yaml` and `reana.yml` filenames.
  * Changes from Bravado to requests to improve download performance.
  * Changes file loading to optimise CLI performance.

* Administrators:

  * Adds Helm chart and switches to Helm-based deployment technique instead of using now-deprecated `reana-cluster`.
  * Adds email notification service to inform administrators about system health.
  * Adds announcement configuration option to display any desired text on the web UI.
  * Adds pinning of all Python dependencies allowing to easily rebuild component images at later times.
  * Adds support for local user management and web forms for sign-in and sign-up functionalities.
  * Adds support for database upgrades using Alembic.
  * Changes installation procedures to move database initialisation and admin creation after Helm installation.
  * Changes service exposure to stop exposing unused Invenio-Accounts views.
  * Changes runtime job instantiation into the configured runtime namespace.
  * Changes CVMFS to be read-only mount.

* Developers:

  * Adds several new `reana-dev` commands to help with merging, releasing, unit testing.
  * Changes base image to use Python 3.8 for all REANA cluster components.
  * Changes pre-requisites to node version 12 and latest npm dependencies.
  * Changes back-end code formatting to respect `black` coding style.
  * Changes front-end code formatting to respect updated `prettier` version coding style.
  * Changes test strategy to start PostgreSQL DB container to run tests locally.
  * Changes auto-generated component documentation to single-page layout.

## 0.6.1 (2020-06-09)

* Administrators:

  * Fixes installation troubles for REANA 0.6.x release series by pinning several dependencies.
  * Upgrades REANA-Commons package to latest Kubernetes Python client version.
  * Amends documentation for `minikube start` to include VirtualBox hypervisor explicitly.

## 0.6.0 (2019-12-27)

* Users:

  * Adds support for HTCondor compute backend for all workflow engines (CWL, Serial, Yadage).
  * Adds support for Slurm compute backend for all workflow engines (CWL, Serial, Yadage).
  * Allows to run hybrid analysis pipelines where different parts of the workflow can run on different compute backends (HTCondor, Kubernetes, Slurm).
  * Adds support for Kerberos authentication mechanism for user workflows.
  * Introduces user secrets management commands `secrets-add`, `secrets-list` and `secrets-delete`.
  * Fixes `upload` command behaviour for uploading very large files.
  * Upgrades CWL workflow engine to 1.0.20191022103248.
  * Upgrades Yadage workflow engine to 0.20.0 with Packtivity 0.14.21.
  * Adds support for Python 3.8.
  * See additional changes in [reana-client 0.6.0 release notes](https://reana-client.readthedocs.io/en/latest/changes.html#version-0-6-0-2019-12-27).

* Administrators:

  * Upgrades to Kubernetes 1.16 and moves Traefik installation to Helm 3.0.0.
  * Creates a new Kubernetes service account for REANA with appropriate permissions.
  * Makes database connection details configurable so that REANA can connect to databases external to the cluster.
  * Autogenerates deployment secrets if not provided by administrator at cluster creation time.
  * Adds an interactive mode on cluster initialisation to allow providing deployment secrets.
  * Adds CERN specific Kerberos configuration files and CERN EOS storage support.
  * See additional changes in [reana-cluster 0.6.0 release notes](https://reana-cluster.readthedocs.io/en/latest/changes.html#version-0-6-0-2019-12-27).

* Developers:

  * Modifies the batch workflow runtime pod creation including an instance of job controller running alongside workflow engine using the sidecar pattern.
  * Adds generic job manager class and provides example classes for CERN HTCondor and CERN Slurm clusters.
  * Provides user secrets to the job container runtime tasks.
  * Adds sidecar container to the Kubernetes job pod if Kerberos authentication is required.
  * Refactors job monitoring using the singleton pattern.
  * Enriches `make` behaviour for developer-oriented installations with live code reload changes and debugging.
  * Enriches `git-status` component status reporting for developers.
  * See additional changes in [individual REANA 0.6.0 platform components](https://reana.readthedocs.io/en/latest/administratorguide.html#components).

## 0.5.0 (2019-04-24)

* Users:

  * Allows to explore workflow results by running interactive Jupyter notebook sessions on the workspace files.
  * Allows to declare computing resources needed for workflow runs, such as access to CVMFS repositories.
  * Improves `reana-client` command-line client with new options to stop workflows, diff workflows, move and remove files.
  * Upgrades CWL engine to 1.0.20181118133959.
  * See additional changes in [reana-client 0.5.0 release notes](https://reana-client.readthedocs.io/en/latest/changes.html#version-0-5-0-2019-04-24).

* Administrators:

  * Upgrades to Kubernetes 1.14, Helm 2.13 and Minikube 1.0.
  * Separates cluster infrastructure pods from runtime workflow engine pods that will be created by workflow controller.
  * Introduces configurable CVMFS and CephFS shared volume mounts.
  * Adds support for optional HTTPS protocol termination.
  * Introduces incoming workflow queue for additional safety in case of user storms.
  * Makes infrastructure pods container image slimmer to reduce the memory footprint.
  * See additional changes in [reana-cluster 0.5.0 release notes](https://reana-cluster.readthedocs.io/en/latest/changes.html#version-0-5-0-2019-04-24).

* Developers:

  * Enhances development process by using git-submodule-like behaviour for shared components.
  * Introduces simple Makefile for (fast) local testing and (slow) nightly building purposes.
  * Centralises logging level and common Celery tasks.
  * Adds helpers for test suite fixtures and improves code coverage.
  * See additional changes in [individual REANA 0.5.0 platform components](https://reana.readthedocs.io/en/latest/administratorguide.html#components).

## 0.4.0 (2018-11-07)

* Uses common OpenAPI client in communications between workflow engines and job
  controller.
* Improves AMQP re-connection handling.
* Enhances test suite and increases code coverage.
* Changes license to MIT.

## 0.3.0 (2018-09-27)

* Introduces new Serial workflow engine for simple sequential workflow needs.
* Enhances progress reporting for CWL, Serial and Yadage workflow engines.
* Simplifies `reana-client` command set and usage scenarios.
* Introduces multi-user capabilities with mandatory access tokens.
* Adds support for multi-node clusters using shared CephFS volumes.
* Adds support for Kubernetes 1.11, Minikube 0.28.2.
* Upgrades CWL workflow engine to use latest `cwltool` version.
* Fixes several bugs such as binary file download with Python 3.

## 0.2.0 (2018-04-23)

* Adds support for Common Workflow Language workflows.
* Adds support for persistent user-selected workflow names.
* Enables file and directory input uploading using absolute paths.
* Enriches `reana-client` and `reana-cluster` command set.
* Reduces verbosity level for commands and improves error messages.

## 0.1.0 (2018-01-30)

* Initial public release.
