"""Known company -> real email domain. Expanded from prototype (21 -> 40).
Only well-known domains; unknown companies still get generic pattern checks."""
KNOWN_COMPANIES = {
    "google": "google.com", "microsoft": "microsoft.com", "amazon": "amazon.com",
    "meta": "meta.com", "apple": "apple.com", "netflix": "netflix.com",
    "infosys": "infosys.com", "tcs": "tcs.com", "wipro": "wipro.com",
    "accenture": "accenture.com", "cognizant": "cognizant.com", "hcltech": "hcltech.com",
    "capgemini": "capgemini.com", "deloitte": "deloitte.com", "ibm": "ibm.com",
    "hexaware": "hexaware.com", "tech mahindra": "techmahindra.com",
    "ltimindtree": "ltimindtree.com", "mphasis": "mphasis.com",
    "persistent": "persistent.com", "birlasoft": "birlasoft.com",
    "flipkart": "flipkart.com", "razorpay": "razorpay.com", "swiggy": "swiggy.in",
    "zomato": "zomato.com", "cred": "cred.club", "phonepe": "phonepe.com",
    "meesho": "meesho.com", "groww": "groww.in", "zerodha": "zerodha.com",
    "paytm": "paytm.com", "ola": "olacabs.com", "freshworks": "freshworks.com",
    "zoho": "zohocorp.com", "atlassian": "atlassian.com", "adobe": "adobe.com",
    "salesforce": "salesforce.com", "oracle": "oracle.com", "sap": "sap.com",
    "uber": "uber.com", "airbnb": "airbnb.com",
}
FREE_EMAIL = {"gmail.com","yahoo.com","yahoo.in","outlook.com","hotmail.com",
              "rediffmail.com","proton.me","icloud.com","aol.com"}
