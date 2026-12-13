# PRD: LiveStock AI

Draft for team review · 14 December 2026

Items marked **Proposed** have not yet been agreed by the team. Items marked **TBC** are to be confirmed.

## 1. Summary

LiveStock AI is an English and Urdu tool that helps new farmers and business owners in Pakistan keep track of their cattle, plan feeding and act on early warnings. The first version is a hackathon-style demonstration for beef and growing cattle covering all of Punjab, to be presented on 15 December 2026 to animal feed alumni to build connections for the next stage.

## 2. Problem

Newcomers who enter animal farming as a business often receive incomplete advice from competitors and general answers from AI tools. Guidance that ignores local conditions, such as temperature and season, can slow growth and cause costly losses, including through late response to disease.

**Why it matters:** newcomers need timely help with daily conditions, feeding and health before small problems become animal losses.

## 3. Users and stakeholders

| Group | Need | Stage |
| --- | --- | --- |
| New farmers | Simple guidance and alerts in Urdu | MVP |
| Business owners | Records and results they can trust, in English | MVP; first expected payers |
| Universities and local organisations | Expert input, data and pilot studies | Next; possible payers |
| Geneticists and researchers | Breeding and performance data | Future |

**Decision makers:** CEO, Manager and Developer. **To consult:** a veterinarian or animal nutritionist, and pilot farmers.

## 4. Goals

1. Help users keep track of their animals.
2. Give advice that helps reduce indirect, preventable losses.
3. Win expert, farmer and partner connections through the demonstration.

**Proposed demo success:** three useful contacts, one potential expert advisor and one organisation interested in a pilot.

## 5. MVP scope

### Included

| Priority | Feature | Done when |
| --- | --- | --- |
| 1 | Batch form: number, age, weight | A batch can be entered and saved |
| 2 | Daily feed estimate | A formula returns a quantity, labelled as an example |
| 3 | Daily log: feed given, inside and outside temperature, weather, optional humidity, health notes | Entries appear in the batch history |
| 4 | Feed and temperature alerts | An out-of-range entry raises a fixed, reviewed message |
| 5 | AI chat with area-specific advice | It uses the records and shows source links |
| 6 | English and Urdu switch | Labels, alerts and chat follow the chosen language |
| 7 | Saved data and a simple chart | Sample data loads and the trend is visible |

### Excluded

Logins, payments, sensors, photo diagnosis, breeding tools, automatic weather services, least-cost feed mixing, buffalo and other animals, and advice on medicated feeds or sick or pregnant animals.

### Demo flow

1. The user chooses a language and district.
2. The user adds a batch of cattle.
3. The app shows an estimated daily feed quantity.
4. The user logs feed, temperature and weather.
5. The app raises an alert.
6. The AI explains it, links its sources and suggests an expert where needed.

## 6. AI and safety design

| Task | Method |
| --- | --- |
| Feed estimate | Formula and reference tables |
| Alerts | Fixed rules with pre-written wording |
| Finding local information | Tavily search limited to trusted domains |
| Explanation and questions | Groq model, with a second model as fallback |

**Trusted domains:** uvas.edu.pk, cuvas.edu.pk, punjab.gov.pk and fao.org.

**Feed estimate (illustrative only):** cattle often eat about 2–3% of body weight daily in dry matter. At 2.5%, a 300 kg animal needs about 7.5 kg of dry matter. Fresh fodder weighs considerably more. An expert must confirm the figures.

**Safety rules**

- Show the notice: “Demonstration only; advice not yet expert-reviewed.”
- Give no confirmed diagnosis or prescription.
- Say when trusted local information cannot be found.
- Take no risky step, such as a farm pilot, before expert consultation.

## 7. Technology

| Part | MVP | Future |
| --- | --- | --- |
| Interface | Streamlit | Full website and Kotlin app |
| Logic | Python | Shared server |
| AI and search | Groq and Tavily | Reviewed as usage grows |
| Storage | Local storage; **Proposed:** SQLite | Server database |
| Code | GitHub | GitHub |

Saved files may be lost when free cloud hosting restarts, so the demo should load sample data automatically. API keys must be kept out of GitHub. Feed rules, language text, units and temperature limits should be kept in separate settings to support other regions later.

## 8. Costs

Figures are estimates in US dollars; provider limits should be rechecked before launch.

| Item | Estimate |
| --- | --- |
| MVP software | About $0 within free plans |
| Tavily | 1,000 free credits a month |
| Database and login, future | Free to start; paid plan from $25 a month |
| Total technical running cost, small launch | About $50–250 a month |
| Payment processing | About 1.5–3.5% per transaction |
| Google Play account | $25 once |

The running total excludes salaries, expert review, legal advice, marketing and payment fees. Payment options to assess: JazzCash, Easypaisa, Raast, PayFast and Safepay.

## 9. Risks

The responses below are **Proposed**.

| Risk | Response | Owner |
| --- | --- | --- |
| Wrong or outdated advice | Trusted sources, fixed safety rules, expert review | Manager |
| Owners or farmers do not log data | Keep entry under one minute and test it | Manager |
| Weak internet | Show clear retry messages and keep a saved demo backup | Developer |
| AI or search limits reached | Fallback model and reuse of saved results | Developer |
| Poor Urdu wording or layout | Test on a phone with a fluent speaker | Developer |
| Data misuse | Ask consent and decide data ownership before a pilot | CEO |
| Legal requirements | Check data, veterinary and feed rules before a pilot | CEO |

## 10. Roadmap

| Stage | Focus |
| --- | --- |
| Now | Punjab cattle demonstration |
| Next | Expert review, farmer pilot, accounts and server database |
| Later | Breeding, targeted improvement of beef production, research tools, buffalo and other animals, sensors and photo screening |
| Long term | Expansion beyond Pakistan |

**Proposed six-month pilot targets:** 20–30 new farmers, at least 60% still logging weekly after two months, and measured changes in mortality or feed efficiency.

## 11. Open questions

- Build schedule: TBC
- Expert advisor: TBC
- Feed reference table, temperature limits and feed alert threshold: TBC
- Price and payment model: TBC
- Do target businesses also fatten buffalo calves?
