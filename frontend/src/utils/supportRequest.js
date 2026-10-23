export const supportCategories = {
  tuition: 'Tuition assistance', medical: 'Medical/rehabilitation support', devices: 'Assistive devices',
  transport: 'Accessible transportation', accommodation: 'Accessible accommodation', learning: 'Specialized academic tools', other: 'Other disability-related support',
};

export function validateSupportDetails(data) {
  const errors = {};
  if (!data.title.trim() || data.title.length > 150) errors.title='Enter a request title (1–150 characters).';
  if (!supportCategories[data.category]) errors.category='Select the support you need.';
  if (data.category==='other' && (data.custom_support.trim().length<3 || data.custom_support.length>100)) errors.custom_support='Please specify the support you need (3–100 characters).';
  if (!/^(?:0|[1-9][0-9]{0,9})(?:\.[0-9]{1,2})?$/.test(data.amount) || Number(data.amount)<=0) errors.amount='Enter a positive amount with at most two decimal places.';
  if (!['low','medium','high'].includes(data.urgency)) errors.urgency='Select a valid urgency.';
  if (data.explanation.trim().length<20 || data.explanation.length>5000) errors.explanation='Explain your disability-related support need (20–5000 characters).';
  if (data.functional_impact.length>5000) errors.functional_impact='Use at most 5000 characters.';
  return errors;
}
