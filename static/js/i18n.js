/**
 * EcoSaksham – Multilingual (i18n) Support
 * Languages: English (en) | Hindi (hi) | Marathi (mr)
 * Strategy: Full text-node replacement — no data-i18n attributes needed.
 * The engine walks every visible text node and replaces known phrases.
 */

// ─────────────────────────── Phrase Maps ───────────────────────────
// Key = exact English phrase as it appears in the DOM.
// Value = { hi: "...", mr: "..." }

const PHRASES = {
  // ── Navbar ──
  "Dashboard":              { hi: "डैशबोर्ड",         mr: "डॅशबोर्ड" },
  "Community Chat":         { hi: "सामुदायिक चैट",    mr: "सामुदायिक चॅट" },
  "BMC Portal":             { hi: "बीएमसी पोर्टल",     mr: "बीएमसी पोर्टल" },
  "NGO Portal":             { hi: "एनजीओ पोर्टल",      mr: "एनजीओ पोर्टल" },
  "View BMC":               { hi: "बीएमसी देखें",       mr: "बीएमसी पहा" },
  "Sign In":                { hi: "साइन इन",            mr: "साइन इन" },
  "Sign Out":               { hi: "साइन आउट",           mr: "साइन आउट" },
  "Get Started":            { hi: "शुरू करें",           mr: "सुरू करा" },
  "My Dashboard":           { hi: "मेरा डैशबोर्ड",      mr: "माझा डॅशबोर्ड" },
  "Notifications":          { hi: "सूचनाएं",             mr: "सूचना" },
  "No notifications":       { hi: "कोई सूचना नहीं",     mr: "कोणतीही सूचना नाही" },
  "Mark all read":          { hi: "सभी पढ़ें",           mr: "सर्व वाचा" },
  "Logout":                 { hi: "लॉगआउट",              mr: "लॉगआउट" },
  "Alerts":                 { hi: "सूचनाएं",             mr: "सूचना" },
  "Chat":                   { hi: "चैट",                 mr: "चॅट" },
  "BMC View":               { hi: "बीएमसी देखें",        mr: "बीएमसी पहा" },

  // ── Auth pages ──
  "Sign in":                { hi: "साइन इन करें",        mr: "साइन इन करा" },
  "Enter your credentials to access your dashboard":
    { hi: "अपना डैशबोर्ड एक्सेस करने के लिए लॉग इन करें", mr: "डॅशबोर्ड उघडण्यासाठी लॉगिन करा" },
  "Email Address":          { hi: "ईमेल पता",             mr: "ईमेल पत्ता" },
  "Password":               { hi: "पासवर्ड",              mr: "संकेतशब्द" },
  "New here?":              { hi: "नए हैं?",               mr: "नवीन आहात?" },
  "Create a free account →":{ hi: "मुफ्त खाता बनाएं →",  mr: "मोफत खाते तयार करा →" },
  "Back to Home":           { hi: "होम पर वापस",           mr: "मुख्यपृष्ठावर परत" },
  "or use a demo account":  { hi: "या डेमो अकाउंट आज़माएं", mr: "किंवा डेमो खाते वापरा" },
  "Try Demo Accounts":      { hi: "डेमो खाते आज़माएं",    mr: "डेमो खाते वापरून पहा" },
  "Community Resident":     { hi: "समुदाय निवासी",        mr: "सामुदायिक रहिवासी" },
  "BMC Worker":             { hi: "बीएमसी कर्मचारी",      mr: "बीएमसी कर्मचारी" },
  "NGO Representative":     { hi: "एनजीओ प्रतिनिधि",     mr: "एनजीओ प्रतिनिधी" },
  "Resident Demo":          { hi: "निवासी डेमो",          mr: "रहिवासी डेमो" },
  "BMC Worker Demo":        { hi: "बीएमसी डेमो",          mr: "बीएमसी डेमो" },
  "NGO Demo":               { hi: "एनजीओ डेमो",           mr: "एनजीओ डेमो" },
  "Welcome back! 👋":       { hi: "वापसी पर स्वागत! 👋",  mr: "पुन्हा स्वागत आहे! 👋" },
  "Your community needs you. Let's make it cleaner.":
    { hi: "आपका समुदाय आपकी जरूरत है। आइए इसे साफ बनाएं।", mr: "तुमच्या समुदायाला तुमची गरज आहे." },

  // ── Dashboard header ──
  "Ward:":                  { hi: "वार्ड:",              mr: "वॉर्ड:" },
  "Eco Points":             { hi: "इको पॉइंट",           mr: "इको गुण" },
  "New Complaint":          { hi: "नई शिकायत",           mr: "नवीन तक्रार" },
  "AI Assistant":           { hi: "एआई सहायक",           mr: "एआई सहाय्यक" },
  "Complaints":             { hi: "शिकायतें",             mr: "तक्रारी" },
  "Resolved":               { hi: "हल किया",              mr: "सोडवले" },

  // ── Stat cards ──
  "My Complaints":          { hi: "मेरी शिकायतें",       mr: "माझ्या तक्रारी" },
  "In Progress":            { hi: "प्रगति में",           mr: "प्रगतीपथावर" },
  "Pending":                { hi: "लंबित",                mr: "प्रलंबित" },
  "Total":                  { hi: "कुल",                  mr: "एकूण" },

  // ── Complaints section ──
  "Complaint":              { hi: "शिकायत",               mr: "तक्रार" },
  "Category":               { hi: "श्रेणी",               mr: "श्रेणी" },
  "Status":                 { hi: "स्थिति",               mr: "स्थिती" },
  "Date":                   { hi: "दिनांक",               mr: "दिनांक" },
  "View":                   { hi: "देखें",                mr: "पहा" },
  "Action":                 { hi: "कार्रवाई",             mr: "कृती" },
  "Resident":               { hi: "निवासी",               mr: "रहिवासी" },
  "Ward":                   { hi: "वार्ड",                mr: "वॉर्ड" },
  "No complaints yet":      { hi: "अभी कोई शिकायत नहीं", mr: "अद्याप कोणतीही तक्रार नाही" },
  "No complaints assigned yet.": { hi: "अभी कोई शिकायत असाइन नहीं", mr: "अद्याप कोणतीही तक्रार नाही" },
  "Found a waste issue? Report it and earn eco points!":
    { hi: "कचरा समस्या मिली? रिपोर्ट करें और इको पॉइंट कमाएं!",
      mr: "कचरा समस्या दिसली? तक्रार करा आणि इको गुण मिळवा!" },
  "Submit First Complaint": { hi: "पहली शिकायत दर्ज करें", mr: "पहिली तक्रार करा" },
  "Assigned Complaints":    { hi: "सौंपी गई शिकायतें",    mr: "नियुक्त तक्रारी" },
  "Search...":              { hi: "खोजें...",              mr: "शोधा..." },
  "Search…":                { hi: "खोजें…",               mr: "शोधा…" },

  // ── Forum ──
  "Community Forum":        { hi: "सामुदायिक मंच",       mr: "सामुदायिक मंच" },
  "Post":                   { hi: "पोस्ट",                mr: "पोस्ट" },
  "No forum posts yet. Start the conversation!":
    { hi: "अभी कोई पोस्ट नहीं। बातचीत शुरू करें!",
      mr: "अद्याप कोणतेही पोस्ट नाही. संवाद सुरू करा!" },
  "Post First Message":     { hi: "पहला संदेश पोस्ट करें", mr: "पहिला संदेश पोस्ट करा" },
  "Write a reply…":         { hi: "जवाब लिखें…",          mr: "उत्तर लिहा…" },

  // ── Learning ──
  "Waste Segregation Learning": { hi: "कचरा पृथक्करण शिक्षा", mr: "कचरा वर्गीकरण शिक्षण" },
  "Read & Listen":          { hi: "पढ़ें और सुनें",       mr: "वाचा आणि ऐका" },
  "Listen in your language":{ hi: "अपनी भाषा में सुनें", mr: "तुमच्या भाषेत ऐका" },

  // ── Leaderboard ──
  "Ward Leaderboard":       { hi: "वार्ड लीडरबोर्ड",     mr: "वॉर्ड लीडरबोर्ड" },
  "pts":                    { hi: "अंक",                  mr: "गुण" },
  "+10 pts per complaint · +20 pts on resolve":
    { hi: "+10 अंक प्रति शिकायत · हल पर +20 अंक",
      mr: "+10 गुण प्रति तक्रार · सोडवल्यावर +20 गुण" },
  "You":                    { hi: "आप",                   mr: "तुम्ही" },

  // ── Quick Actions ──
  "Quick Actions":          { hi: "त्वरित कार्रवाई",      mr: "जलद क्रिया" },
  "Photo Complaint":        { hi: "फोटो शिकायत",          mr: "फोटो तक्रार" },
  "Voice Complaint":        { hi: "आवाज शिकायत",          mr: "आवाज तक्रार" },
  "AI Waste Assistant":     { hi: "एआई कचरा सहायक",       mr: "एआई कचरा सहाय्यक" },
  "Post to Forum":          { hi: "मंच पर पोस्ट करें",    mr: "मंचावर पोस्ट करा" },

  // ── Daily Tip ──
  "Daily Eco Tip":          { hi: "दैनिक इको टिप",        mr: "दैनंदिन इको टिप" },

  // ── BMC Portal ──
  "BMC Worker Portal":      { hi: "बीएमसी कार्यकर्ता पोर्टल", mr: "बीएमसी कर्मचारी पोर्टल" },
  "Schedule Meeting":       { hi: "बैठक शेड्यूल करें",    mr: "बैठक नियोजित करा" },
  "Filter":                 { hi: "फ़िल्टर",               mr: "फिल्टर" },
  "Resolution Overview":    { hi: "समाधान अवलोकन",        mr: "निराकरण आढावा" },
  "Meetings":               { hi: "बैठकें",                mr: "बैठका" },
  "No meetings scheduled.": { hi: "कोई बैठक नहीं",        mr: "कोणतीही बैठक नाही" },
  "Organized by:":          { hi: "आयोजक:",                mr: "आयोजक:" },
  "Join":                   { hi: "शामिल हों",             mr: "सामील व्हा" },

  // ── Report Buttons ──
  "⬇ Daily Report (PDF)":  { hi: "⬇ दैनिक रिपोर्ट (PDF)", mr: "⬇ दैनंदिन अहवाल (PDF)" },
  "⬇ Weekly Report (PDF)": { hi: "⬇ साप्ताहिक रिपोर्ट (PDF)", mr: "⬇ साप्ताहिक अहवाल (PDF)" },
  "Generate Impact Report": { hi: "प्रभाव रिपोर्ट बनाएं", mr: "प्रभाव अहवाल तयार करा" },

  // ── NGO Portal ──
  "NGO Dashboard":          { hi: "एनजीओ डैशबोर्ड",      mr: "एनजीओ डॅशबोर्ड" },
  "Impact Reports":         { hi: "प्रभाव रिपोर्ट",       mr: "प्रभाव अहवाल" },
  "Ward Statistics":        { hi: "वार्ड सांख्यिकी",      mr: "वॉर्ड आकडेवारी" },
  "Top Eco-Warriors":       { hi: "शीर्ष इको-योद्धा",     mr: "शीर्ष इको-योद्धे" },
  "All Complaints":         { hi: "सभी शिकायतें",         mr: "सर्व तक्रारी" },

  // ── Chat ──
  "Community Chat":         { hi: "सामुदायिक चैट",        mr: "सामुदायिक चॅट" },
  "Chat Rooms":             { hi: "चैट कक्ष",              mr: "चॅट खोल्या" },
  "Type a message…":        { hi: "संदेश टाइप करें…",     mr: "संदेश टाइप करा…" },
  "Load older messages":    { hi: "पुराने संदेश लोड करें", mr: "जुने संदेश लोड करा" },
  "No messages yet. Be the first to say something!":
    { hi: "अभी कोई संदेश नहीं। पहले कुछ कहें!",
      mr: "अद्याप कोणताही संदेश नाही. पहिले काही सांगा!" },
  "Safe Space":             { hi: "सुरक्षित जगह",          mr: "सुरक्षित जागा" },

  // ── Modals – Complaint form ──
  "Submit New Complaint":   { hi: "नई शिकायत दर्ज करें",  mr: "नवीन तक्रार सबमिट करा" },
  "Earn +10 Eco Points on submission": { hi: "दर्ज करने पर +10 इको पॉइंट", mr: "सबमिट केल्यावर +10 इको गुण" },
  "Complaint Title *":      { hi: "शिकायत शीर्षक *",       mr: "तक्रारीचे शीर्षक *" },
  "Description *":          { hi: "विवरण *",               mr: "वर्णन *" },
  "Describe the issue in detail…": { hi: "समस्या का विस्तार से वर्णन करें…", mr: "समस्येचे तपशीलवार वर्णन करा…" },
  "Ward / Area":            { hi: "वार्ड / क्षेत्र",        mr: "वॉर्ड / क्षेत्र" },
  "Location (auto-detect)": { hi: "स्थान (स्वतः पहचानें)", mr: "स्थान (स्वयं शोधा)" },
  "Click → to detect":      { hi: "→ दबाएं पहचानने के लिए", mr: "→ दाबा शोधण्यासाठी" },
  "Upload Photo":           { hi: "फोटो अपलोड करें",       mr: "फोटो अपलोड करा" },
  "Voice Feedback":         { hi: "आवाज प्रतिक्रिया",      mr: "आवाज प्रतिसाद" },
  "Not recording":          { hi: "रिकॉर्ड नहीं हो रहा",   mr: "रेकॉर्डिंग नाही" },
  "Record":                 { hi: "रिकॉर्ड करें",          mr: "रेकॉर्ड करा" },
  "Submit Complaint":       { hi: "शिकायत दर्ज करें",      mr: "तक्रार सबमिट करा" },
  "Cancel":                 { hi: "रद्द करें",              mr: "रद्द करा" },

  // ── Modal – Forum ──
  "Post to Forum":          { hi: "मंच पर पोस्ट करें",    mr: "मंचावर पोस्ट करा" },
  "Title *":                { hi: "शीर्षक *",              mr: "शीर्षक *" },
  "Your Message *":         { hi: "आपका संदेश *",          mr: "तुमचा संदेश *" },
  "Tag":                    { hi: "टैग",                   mr: "टॅग" },

  // ── Modal – Meeting ──
  "Meeting Title *":        { hi: "बैठक शीर्षक *",         mr: "बैठकीचे शीर्षक *" },
  "Description":            { hi: "विवरण",                 mr: "वर्णन" },
  "Mode":                   { hi: "तरीका",                 mr: "मोड" },
  "Location / Venue":       { hi: "स्थान / वेन्यू",        mr: "ठिकाण / व्हेन्यू" },
  "Meeting Link":           { hi: "बैठक लिंक",             mr: "बैठकीची लिंक" },
  "Schedule & Notify All":  { hi: "शेड्यूल करें और सूचित करें", mr: "नियोजित करा आणि सूचित करा" },
  "Online (Video Call)":    { hi: "ऑनलाइन (वीडियो कॉल)",  mr: "ऑनलाइन (व्हिडिओ कॉल)" },
  "Offline (In-person)":    { hi: "ऑफलाइन (व्यक्तिगत)",   mr: "ऑफलाइन (प्रत्यक्ष)" },
  "Send Response":          { hi: "जवाब भेजें",            mr: "प्रतिसाद पाठवा" },
  "Update Status *":        { hi: "स्थिति अपडेट करें *",   mr: "स्थिती अपडेट करा *" },
  "Message":                { hi: "संदेश",                 mr: "संदेश" },
  "Describe the action taken...": { hi: "की गई कार्रवाई बताएं...", mr: "केलेली कृती सांगा..." },
  "Attach Media (Photo / Video / Voice)": { hi: "मीडिया संलग्न करें", mr: "मीडिया जोडा" },
  "Or Record Voice Response": { hi: "या आवाज जवाब रिकॉर्ड करें", mr: "किंवा आवाज प्रतिसाद रेकॉर्ड करा" },

  // ── Footer ──
  "Empowering Communities for a Cleaner Tomorrow 🌱":
    { hi: "एक स्वच्छ कल के लिए समुदायों को सशक्त बनाना 🌱",
      mr: "स्वच्छ उद्यासाठी समुदायांना सक्षम करणे 🌱" },
  "BMC Helpline:":          { hi: "बीएमसी हेल्पलाइन:",    mr: "बीएमसी हेल्पलाइन:" },
  "Home":                   { hi: "होम",                   mr: "मुख्यपृष्ठ" },
  "Register":               { hi: "पंजीकरण",               mr: "नोंदणी" },

  // ── Register page ──
  "Create Account":         { hi: "खाता बनाएं",           mr: "खाते तयार करा" },
  "Full Name":              { hi: "पूरा नाम",              mr: "पूर्ण नाव" },
  "Role":                   { hi: "भूमिका",                mr: "भूमिका" },
  "Phone Number":           { hi: "फोन नंबर",              mr: "फोन नंबर" },
  "Already have an account?": { hi: "पहले से खाता है?",   mr: "आधीच खाते आहे?" },

  // ── Generic ──
  "Submit":                 { hi: "जमा करें",              mr: "सबमिट करा" },
  "Save":                   { hi: "सहेजें",                mr: "जतन करा" },
  "Close":                  { hi: "बंद करें",              mr: "बंद करा" },
  "Send":                   { hi: "भेजें",                 mr: "पाठवा" },
  "Respond":                { hi: "जवाब दें",              mr: "प्रतिसाद द्या" },
  "online":                 { hi: "ऑनलाइन",                mr: "ऑनलाइन" },
  "offline":                { hi: "ऑफलाइन",               mr: "ऑफलाइन" },
  "Loading…":               { hi: "लोड हो रहा है…",        mr: "लोड होत आहे…" },
  "Not assigned":           { hi: "नियुक्त नहीं",          mr: "नियुक्त नाही" },
  "Role:":                  { hi: "भूमिका:",               mr: "भूमिका:" },
};

// ─────────────────────────── Engine ───────────────────────────

const I18N = (() => {
  const STORAGE_KEY = "eco_lang";
  // Cache of original English text nodes so we can switch back correctly
  const originalTexts = new WeakMap();

  function getLang() {
    return localStorage.getItem(STORAGE_KEY) || "en";
  }

  function setLang(lang) {
    localStorage.setItem(STORAGE_KEY, lang);
    document.documentElement.lang = lang === "hi" ? "hi" : lang === "mr" ? "mr" : "en";
    applyAll(lang);
    updateSwitcher(lang);
  }

  // Walk all text nodes in the document body, skip scripts/styles
  function walkTextNodes(root, callback) {
    const walker = document.createTreeWalker(
      root,
      NodeFilter.SHOW_TEXT,
      {
        acceptNode(node) {
          const parent = node.parentElement;
          if (!parent) return NodeFilter.FILTER_REJECT;
          const tag = parent.tagName;
          if (["SCRIPT","STYLE","NOSCRIPT","TEXTAREA","CODE","PRE"].includes(tag))
            return NodeFilter.FILTER_REJECT;
          if (parent.classList.contains("notranslate")) return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_ACCEPT;
        }
      }
    );
    let node;
    while ((node = walker.nextNode())) callback(node);
  }

  function applyAll(lang) {
    walkTextNodes(document.body, node => {
      // Save original English text on first run
      if (!originalTexts.has(node)) {
        originalTexts.set(node, node.textContent);
      }
      const original = originalTexts.get(node).trim();
      if (!original) return;

      if (lang === "en") {
        // Restore original
        node.textContent = originalTexts.get(node);
        return;
      }

      // Try exact match first
      if (PHRASES[original] && PHRASES[original][lang]) {
        node.textContent = node.textContent.replace(
          original,
          PHRASES[original][lang]
        );
        return;
      }

      // Try substring replacement for each phrase
      let text = originalTexts.get(node);
      let changed = false;
      for (const [en, translations] of Object.entries(PHRASES)) {
        if (translations[lang] && text.includes(en)) {
          text = text.split(en).join(translations[lang]);
          changed = true;
        }
      }
      if (changed) node.textContent = text;
    });

    // Also handle placeholders
    document.querySelectorAll("input[placeholder],textarea[placeholder]").forEach(el => {
      if (!el.dataset.origPlaceholder) {
        el.dataset.origPlaceholder = el.placeholder;
      }
      const orig = el.dataset.origPlaceholder.trim();
      if (lang === "en") {
        el.placeholder = el.dataset.origPlaceholder;
      } else if (PHRASES[orig] && PHRASES[orig][lang]) {
        el.placeholder = PHRASES[orig][lang];
      }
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
    applyAll(lang);
    updateSwitcher(lang);
    // Bind switcher buttons
    document.querySelectorAll(".lang-btn").forEach(btn => {
      btn.addEventListener("click", () => setLang(btn.dataset.lang));
    });
    // Re-apply after any Bootstrap modal opens (modal content may render later)
    document.addEventListener("shown.bs.modal", () => {
      const lang = getLang();
      if (lang !== "en") applyAll(lang);
    });
  }

  return { init, setLang, getLang };
})();

document.addEventListener("DOMContentLoaded", I18N.init);

