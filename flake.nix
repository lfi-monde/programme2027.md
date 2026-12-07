{
  description = "Source-faithful Markdown corpus of the LFI 2027 programme and related publications";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];

      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});

      pythonFor =
        pkgs:
        pkgs.python3.withPackages (
          ps: with ps; [
            beautifulsoup4
            httpx
            markdownify
            pyyaml
            pytest
          ]
        );

      testProgram =
        pkgs:
        pkgs.writeShellScript "lfi-programme-tests" ''
          shopt -s nullglob
          tests=(tests/test_*.py)
          if [ ''${#tests[@]} -eq 0 ]; then
            echo "no tests found; skipping"
            exit 0
          fi
          export PYTHONDONTWRITEBYTECODE=1
          exec ${pythonFor pkgs}/bin/pytest -q -p no:cacheprovider "$@"
        '';
    in
    {
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
          packages = [
            (pythonFor pkgs)
            pkgs.direnv
          ];

          shellHook = ''
            if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
              git config core.hooksPath "$(git rev-parse --show-toplevel)/.githooks"
            fi
          '';
        };
      });

      apps = forAllSystems (pkgs: {
        default = {
          type = "app";
          program = "${testProgram pkgs}";
          meta.description = "Run the LFI programme tooling tests";
        };
        tests = {
          type = "app";
          program = "${testProgram pkgs}";
          meta.description = "Run the LFI programme tooling tests";
        };
      });

      checks = forAllSystems (pkgs: {
        tests = pkgs.runCommand "lfi-programme-tests" { nativeBuildInputs = [ (pythonFor pkgs) ]; } ''
          cp -r ${./.} source
          cd source
          shopt -s nullglob
          tests=(tests/test_*.py)
          if [ ''${#tests[@]} -eq 0 ]; then
            echo "no tests found; skipping"
          else
            PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider
          fi
          touch $out
        '';
      });
    };
}
