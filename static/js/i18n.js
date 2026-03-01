/**
 * EcoSaksham – Multilingual (i18n) Support
 * Languages: English (en) | Hindi (hi) | Marathi (mr)
 * No API key required – pure static dictionary approach.
 */

const TRANSLATIONS = {
  en: {
    // Navbar
    "nav.dashboard":      "Dashboard",
    "nav.bmc_portal":     "BMC Portal",
    "nav.ngo_portal":     "NGO Portal",
    "nav.view_bmc":       "View BMC",
    "nav.community_chat": "Community Chat",
    "nav.sign_in":        "Sign In",
    "nav.get_started":    "Get Started",
    "nav.sign_out":       "Sign Out",
    "nav.my_dashboard":   "My Dashboard",
    "nav.notifications":  "Notifications",
    "nav.no_notif":       "No notifications",
    "nav.mark_all_read":  "Mark all read",
    "nav.unread":         "unread",

    // Buttons / common
    "btn.submit":          "Submit",
    "btn.cancel":          "Cancel",
    "btn.save":            "Save",
    "btn.delete":          "Delete",
    "btn.download_daily":  "⬇ Daily Report (PDF)",
    "btn.download_weekly": "⬇ Weekly Report (PDF)",
    "btn.generate_report": "Generate Impact Report",
    "btn.send":            "Send",
    "btn.load_older":      "Load older messages",

    // Dashboard
    "dash.my_complaints":   "My Complaints",
    "dash.new_complaint":   "New Complaint",
    "dash.forum":           "Community Forum",
    "dash.leaderboard":     "Leaderboard",
    "dash.learning":        "Learn",
    "dash.points":          "points",

    // BMC / NGO
    "bmc.title":            "BMC Worker Portal",
    "bmc.complaints":       "Complaints",
    "bmc.meetings":         "Meetings",
    "bmc.reports":          "Reports",
    "ngo.title":            "NGO Dashboard",
    "ngo.impact":           "Impact Reports",
    "ngo.ward_stats":       "Ward Statistics",

    // Chat
    "chat.title":           "Community Chat",
    "chat.placeholder":     "Type a message…",
    "chat.rooms":           "Chat Rooms",
    "chat.you":             "You",
    "chat.joined":          "joined the room",

    // Complaints
    "comp.title":           "Title",
    "comp.description":     "Description",
    "comp.category":        "Category",
    "comp.ward":            "Ward",
    "comp.status":          "Status",
    "comp.pending":         "Pending",
    "comp.in_progress":     "In Progress",
    "comp.resolved":        "Resolved",
    "comp.created":         "Created",

    // Auth
    "auth.login_title":     "Sign In to EcoSaksham",
    "auth.email":           "Email Address",
    "auth.password":        "Password",
    "auth.login_btn":       "Sign In",
    "auth.register_title":  "Create Account",
    "auth.name":            "Full Name",
    "auth.role":            "Role",
    "auth.phone":           "Phone Number",
    "auth.register_btn":    "Create Account",
    "auth.already":         "Already have an account?",
    "auth.no_account":      "Don't have an account?",

    // Footer
    "footer.tagline":       "Empowering Communities for a Cleaner Tomorrow 🌱",
    "footer.helpline":      "BMC Helpline:",
  },

  hi: {
    "nav.dashboard":      "डैशबोर्ड",
    "nav.bmc_portal":     "बीएमसी पोर्टल",
    "nav.ngo_portal":     "एनजीओ पोर्टल",
    "nav.view_bmc":       "बीएमसी देखें",
    "nav.community_chat": "सामुदायिक चैट",
    "nav.sign_in":        "साइन इन",
    "nav.get_started":    "शुरू करें",
    "nav.sign_out":       "साइन आउट",
    "nav.my_dashboard":   "मेरा डैशबोर्ड",
    "nav.notifications":  "सूचनाएं",
    "nav.no_notif":       "कोई सूचना नहीं",
    "nav.mark_all_read":  "सभी पढ़ें",
    "nav.unread":         "अपठित",

    "btn.submit":          "जमा करें",
    "btn.cancel":          "रद्द करें",
    "btn.save":            "सहेजें",
    "btn.delete":          "हटाएं",
    "btn.download_daily":  "⬇ दैनिक रिपोर्ट (PDF)",
    "btn.download_weekly": "⬇ साप्ताहिक रिपोर्ट (PDF)",
    "btn.generate_report": "प्रभाव रिपोर्ट बनाएं",
    "btn.send":            "भेजें",
    "btn.load_older":      "पुराने संदेश लोड करें",

    "dash.my_complaints":   "मेरी शिकायतें",
    "dash.new_complaint":   "नई शिकायत",
    "dash.forum":           "सामुदायिक मंच",
    "dash.leaderboard":     "लीडरबोर्ड",
    "dash.learning":        "सीखें",
    "dash.points":          "अंक",

    "bmc.title":            "बीएमसी कार्यकर्ता पोर्टल",
    "bmc.complaints":       "शिकायतें",
    "bmc.meetings":         "बैठकें",
    "bmc.reports":          "रिपोर्ट",
    "ngo.title":            "एनजीओ डैशबोर्ड",
    "ngo.impact":           "प्रभाव रिपोर्ट",
    "ngo.ward_stats":       "वार्ड सांख्यिकी",

    "chat.title":           "सामुदायिक चैट",
    "chat.placeholder":     "संदेश टाइप करें…",
    "chat.rooms":           "चैट कक्ष",
    "chat.you":             "आप",
    "chat.joined":          "कक्ष में शामिल हुए",

    "comp.title":           "शीर्षक",
    "comp.description":     "विवरण",
    "comp.category":        "श्रेणी",
    "comp.ward":            "वार्ड",
    "comp.status":          "स्थिति",
    "comp.pending":         "लंबित",
    "comp.in_progress":     "प्रगति में",
    "comp.resolved":        "हल किया",
    "comp.created":         "बनाया गया",

    "auth.login_title":     "ईकोसक्षम में साइन इन करें",
    "auth.email":           "ईमेल पता",
    "auth.password":        "पासवर्ड",
    "auth.login_btn":       "साइन इन",
    "auth.register_title":  "खाता बनाएं",
    "auth.name":            "पूरा नाम",
    "auth.role":            "भूमिका",
    "auth.phone":           "फोन नंबर",
    "auth.register_btn":    "खाता बनाएं",
    "auth.already":         "पहले से खाता है?",
    "auth.no_account":      "खाता नहीं है?",

    "footer.tagline":       "एक स्वच्छ कल के लिए समुदायों को सशक्त बनाना 🌱",
    "footer.helpline":      "बीएमसी हेल्पलाइन:",
  },

  mr: {
    "nav.dashboard":      "डॅशबोर्ड",
    "nav.bmc_portal":     "बीएमसी पोर्टल",
    "nav.ngo_portal":     "एनजीओ पोर्टल",
    "nav.view_bmc":       "बीएमसी पहा",
    "nav.community_chat": "सामुदायिक चॅट",
    "nav.sign_in":        "साइन इन",
    "nav.get_started":    "सुरू करा",
    "nav.sign_out":       "साइन आउट",
    "nav.my_dashboard":   "माझा डॅशबोर्ड",
    "nav.notifications":  "सूचना",
    "nav.no_notif":       "कोणतीही सूचना नाही",
    "nav.mark_all_read":  "सर्व वाचा",
    "nav.unread":         "न वाचलेले",

    "btn.submit":          "सबमिट करा",
    "btn.cancel":          "रद्द करा",
    "btn.save":            "जतन करा",
    "btn.delete":          "हटवा",
    "btn.download_daily":  "⬇ दैनंदिन अहवाल (PDF)",
    "btn.download_weekly": "⬇ साप्ताहिक अहवाल (PDF)",
    "btn.generate_report": "प्रभाव अहवाल तयार करा",
    "btn.send":            "पाठवा",
    "btn.load_older":      "जुने संदेश लोड करा",

    "dash.my_complaints":   "माझ्या तक्रारी",
    "dash.new_complaint":   "नवीन तक्रार",
    "dash.forum":           "सामुदायिक मंच",
    "dash.leaderboard":     "लीडरबोर्ड",
    "dash.learning":        "शिका",
    "dash.points":          "गुण",

    "bmc.title":            "बीएमसी कर्मचारी पोर्टल",
    "bmc.complaints":       "तक्रारी",
    "bmc.meetings":         "बैठका",
    "bmc.reports":          "अहवाल",
    "ngo.title":            "एनजीओ डॅशबोर्ड",
    "ngo.impact":           "प्रभाव अहवाल",
    "ngo.ward_stats":       "वॉर्ड आकडेवारी",

    "chat.title":           "सामुदायिक चॅट",
    "chat.placeholder":     "संदेश टाइप करा…",
    "chat.rooms":           "चॅट खोल्या",
    "chat.you":             "तुम्ही",
    "chat.joined":          "खोलीत सामील झाले",

    "comp.title":           "शीर्षक",
    "comp.description":     "वर्णन",
    "comp.category":        "श्रेणी",
    "comp.ward":            "वॉर्ड",
    "comp.status":          "स्थिती",
    "comp.pending":         "प्रलंबित",
    "comp.in_progress":     "प्रगतीपथावर",
    "comp.resolved":        "सोडवले",
    "comp.created":         "तयार केले",

    "auth.login_title":     "इकोसक्षम मध्ये साइन इन करा",
    "auth.email":           "ईमेल पत्ता",
    "auth.password":        "संकेतशब्द",
    "auth.login_btn":       "साइन इन",
    "auth.register_title":  "खाते तयार करा",
    "auth.name":            "पूर्ण नाव",
    "auth.role":            "भूमिका",
    "auth.phone":           "फोन नंबर",
    "auth.register_btn":    "खाते तयार करा",
    "auth.already":         "आधीच खाते आहे?",
    "auth.no_account":      "खाते नाही?",

    "footer.tagline":       "स्वच्छ उद्यासाठी समुदायांना सक्षम करणे 🌱",
    "footer.helpline":      "बीएमसी हेल्पलाइन:",
  }
};

// ─────────────────────────── Core i18n Engine ───────────────────────────

const I18N = (() => {
  const STORAGE_KEY = "eco_lang";

  function getLang() {
    return localStorage.getItem(STORAGE_KEY) || "en";
  }

  function setLang(lang) {
    localStorage.setItem(STORAGE_KEY, lang);
    document.documentElement.lang = lang;
    apply(lang);
    updateSwitcher(lang);
  }

  function t(key, lang) {
    lang = lang || getLang();
    return (TRANSLATIONS[lang] && TRANSLATIONS[lang][key]) ||
           (TRANSLATIONS["en"] && TRANSLATIONS["en"][key]) ||
           key;
  }

  function apply(lang) {
    // data-i18n attribute: replace text content
    document.querySelectorAll("[data-i18n]").forEach(el => {
      const key = el.getAttribute("data-i18n");
      const val = t(key, lang);
      if (el.tagName === "INPUT" || el.tagName === "TEXTAREA") {
        el.placeholder = val;
      } else {
        el.textContent = val;
      }
    });
    // data-i18n-placeholder: only set placeholder
    document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
      el.placeholder = t(el.getAttribute("data-i18n-placeholder"), lang);
    });
    // data-i18n-title: set title attribute
    document.querySelectorAll("[data-i18n-title]").forEach(el => {
      el.title = t(el.getAttribute("data-i18n-title"), lang);
    });
  }

  function updateSwitcher(lang) {
    document.querySelectorAll(".lang-btn").forEach(btn => {
      btn.classList.toggle("active", btn.dataset.lang === lang);
    });
  }

  function init() {
    const lang = getLang();
    document.documentElement.lang = lang;
    apply(lang);
    updateSwitcher(lang);
    // Bind switcher buttons
    document.querySelectorAll(".lang-btn").forEach(btn => {
      btn.addEventListener("click", () => setLang(btn.dataset.lang));
    });
  }

  return { init, setLang, getLang, t };
})();

document.addEventListener("DOMContentLoaded", I18N.init);
