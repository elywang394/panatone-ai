// Hand-edited settings for the listening test. This file is NOT overwritten by
// tools/prepare_site_assets.py.
window.PANATONE_SETTINGS = {
  // URL of your deployed Google Apps Script web app (see backend/README.md).
  // Leave as "" for local-only demo mode: votes are then stored only in the
  // visitor's own browser and the progress bars show just that visitor's votes.
  ENDPOINT: "",

  // true  = visitors hear "Audio A" / "Audio B" in a random order per set, and
  //         we reveal which one was our pipeline only after they vote.
  // false = clips are labelled "Our Pipeline" / "ACE" up front.
  // Blind is strongly recommended: labels bias listeners.
  BLIND: true
};
