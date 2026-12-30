// Test harness only; never included in the customer UI.
import {BrowserVault} from "./browser-vault.mjs";
globalThis.vault=new BrowserVault();
globalThis.vaultReady=true;
