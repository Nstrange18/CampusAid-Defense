import { supportCategories } from './supportRequest.js';

export function campaignCategoryOptions(campaigns) {
  // Keep exact API labels so historical/custom purposes remain selectable too.
  return [...new Set([
    ...Object.values(supportCategories),
    ...campaigns.map(campaign => campaign.purpose)
      .filter(purpose => typeof purpose === 'string' && purpose.trim()),
  ])];
}
