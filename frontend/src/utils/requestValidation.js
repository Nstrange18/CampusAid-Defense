import * as z from 'zod';

export const requestSchema = z.object({
  title: z.string().trim().max(150).min(1, "Campaign title is required"),
  description: z.string().trim().max(5000).min(10, "Description must be at least 10 characters"),
  purpose: z.string().trim().max(100).min(1, "Purpose/Category is required"),
  amountNeeded: z.string().trim().regex(/^(?:0|[1-9][0-9]{0,9})(?:\.[0-9]{1,2})?$/, "Enter up to 9,999,999,999.99 with at most two decimal places").refine(v => Number(v) > 0, "Amount must be positive"),
  urgencyLevel: z.enum(["low", "medium", "high"]),
  supportNeedDescription: z.string().trim().max(5000).min(20, "Please describe the support you need"),
  functionalImpact: z.string().trim().max(5000).min(20, "Please describe how the disability affects your studies"),
  requestedSupportType: z.string().trim().max(100).min(1, "Support type is required"),
  publicStory: z.string().trim().max(3000).refine(v => !v || v.length >= 20, "Public story must contain 20–3000 characters when provided"),
  displayPreference: z.enum(["full_name", "first_name_initial", "anonymous"]),
  publicConsent: z.boolean(),
  
  // Optional bank fields: if one is entered, all three must be entered.
  bankName: z.string().trim().max(100).optional().or(z.literal("")),
  accountName: z.string().trim().max(150).optional().or(z.literal("")),
  accountNumber: z.string().trim().optional().or(z.literal("")),
}).superRefine((data, ctx) => {
  if (data.publicConsent && !data.publicStory) ctx.addIssue({ code: z.ZodIssueCode.custom, message: "Provide a public story before consenting, or leave consent unchecked for private review", path: ["publicStory"] });
  const hasBank = (data.bankName && data.bankName.trim() !== "") || 
                  (data.accountName && data.accountName.trim() !== "") || 
                  (data.accountNumber && data.accountNumber.trim() !== "");
  if (hasBank) {
    if (!data.bankName || data.bankName.trim() === "") {
      ctx.addIssue({ code: z.ZodIssueCode.custom, message: "Bank name is required if entering details", path: ["bankName"] });
    }
    if (!data.accountName || data.accountName.trim() === "") {
      ctx.addIssue({ code: z.ZodIssueCode.custom, message: "Account name is required if entering details", path: ["accountName"] });
    }
    if (!data.accountNumber || data.accountNumber.trim() === "") {
      ctx.addIssue({ code: z.ZodIssueCode.custom, message: "Account number is required if entering details", path: ["accountNumber"] });
    } else if (!/^\d{10}$/.test(data.accountNumber)) {
      ctx.addIssue({ code: z.ZodIssueCode.custom, message: "Account number must contain exactly 10 digits", path: ["accountNumber"] });
    }
  }
});
