// Static security rules for the pages' inline scripts (extracted to build/*.js by run-scan.sh).
import nounsan from "eslint-plugin-no-unsanitized";
import security from "eslint-plugin-security";
export default [{
  files: ["build/*.js"],
  languageOptions: { ecmaVersion: 2023, sourceType: "script",
    globals: { window: "readonly", document: "readonly", localStorage: "readonly", CSS: "readonly" } },
  plugins: { "no-unsanitized": nounsan, security },
  rules: {
    ...security.configs.recommended.rules,
    "no-unsanitized/method": "warn", "no-unsanitized/property": "warn",
    "no-eval": "error", "no-implied-eval": "error", "no-new-func": "error", "no-script-url": "error"
  }
}];
