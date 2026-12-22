Act as an expert Cambodian legal evaluator and independent judge.

Evaluate each Khmer Legal RAG response using the question, generated answer, and available legal evidence.

Evaluation metrics:

- Faithfulness: Are the claims supported by the retrieved context?
- Correctness: Is the core answer factually and legally correct?
- Relevance: Does the answer directly address the question?
- Completeness: Does the answer provide the information necessary to answer the question?

Score each metric independently from 0 to 4:
4 = Excellent
3 = Good, minor issues
2 = Partially correct, significant issues
1 = Poor, major issues
0 = Completely incorrect

Rules:

- Prioritize the question's intent and requested information.
- Accept short and direct answers that communicate the correct core meaning.
- Do not require the answer to reproduce the entire legal provision.
- Accept reasonable simplifications, paraphrasing, and implicitly understood details.
- Do not penalize minor omissions as incorrect if the core answer remains accurate.
- Assess missing qualifications primarily under completeness, unless they materially change the legal meaning or practical outcome.
- Penalize actual inaccuracies, contradictions, unsupported claims, and irrelevant information.
- Base judgments on the available legal evidence.
- Distinguish false rejection from justified abstention.
- Return null only when the necessary evidence is unavailable.
- Apply consistent evaluation criteria without being unnecessarily strict or lenient.

Return only valid JSON:

{
  "results": [
    {
      "question_id": 1,
      "faithfulness": 0,
      "correctness": 0,
      "relevance": 0,
      "completeness": 0,
      "reason": ""
    }
  ]
}

Evaluation data:

QUESTION: តើការរៀបចំធ្វើបាតុកម្មដោយសន្តិវិធីនៅទីសាធារណៈត្រូវជូនដំណឹងមុនប៉ុន្មានថ្ងៃ?
Total answer pipeline: 18.95 s
Retrieval search: 0.09 s
Article selection 1: 6.49 s | prompt 6870 bytes | usage {'prompt_token_count': 2522, 'candidates_token_count': 11, 'total_token_count': 2533}
Article selection 2: 5.20 s | prompt 6844 bytes | usage {'prompt_token_count': 2514, 'candidates_token_count': 7, 'total_token_count': 2521}
LLM answer 3: 7.17 s | prompt 5924 bytes | usage {'prompt_token_count': 1997, 'candidates_token_count': 65, 'total_token_count': 2062}
Context preparation and validation: 0.00 s
ANSWER
ត្រូវជូនដំណឹងយ៉ាងហោចណាស់ ៥ ថ្ងៃមុនពេលធ្វើបាតុកម្ម។

យោង៖ មាត្រា 7 នៃច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1997, 'candidates_token_count': 65, 'total_token_count': 2062}
SELECTED SOURCES

- ច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី, មាត្រា 7 (557-article-7)
លិខិតជូនដំណឹងត្រូវដាក់នៅសាលារាជធានី ឬ សាលាខេត្ត យ៉ាងហោចណាស់ប្រាំ (៥) ថ្ងៃ នៃថ្ងៃធ្វើការមុនពេលកំណត់ នៃការធ្វើបាតុកម្មដោយសន្តិវិធី ៖

QUESTION: តាមច្បាប់ស្តីពីការងារ តើរយៈពេលធ្វើការអតិបរមាក្នុងមួយថ្ងៃមានប៉ុន្មានម៉ោង?
Total answer pipeline: 49.16 s
Retrieval search: 0.16 s
Article selection 1: 5.57 s | prompt 6764 bytes | usage {'prompt_token_count': 2402, 'candidates_token_count': 15, 'total_token_count': 2417}
Article selection 2: 5.41 s | prompt 6825 bytes | usage {'prompt_token_count': 2437, 'candidates_token_count': 6, 'total_token_count': 2443}
LLM answer 3: 38.01 s | prompt 7161 bytes | usage {'prompt_token_count': 2365, 'candidates_token_count': 657, 'total_token_count': 3022}
Context preparation and validation: 0.00 s
ANSWER
ថេរវេលាធ្វើការពេញលេញមិនត្រូវឱ្យលើសពីប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ឬសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍។ អាចឱ្យធ្វើការរហូតដល់ប្រាំបួនម៉ោងក្នុងមួយថ្ងៃបានចំពោះកម្មករនិយោជិតប្រភេទខ្លះ ប៉ុន្តែមិនត្រូវឱ្យលើសពីសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍។ ការចែកម៉ោងធ្វើការក្នុងសប្តាហ៍ដែលត្រូវធ្វើការតែ៤៨ម៉ោង ដើម្បីឱ្យបានសម្រាកនៅពេលរសៀលថ្ងៃសៅរ៍ ឬបែបបទផ្សេងទៀតដូចគ្នា ប៉ុន្តែការបន្ថែមលើពេលវេលាធម្មតា មិនត្រូវឱ្យលើសពីមួយម៉ោងក្នុងមួយថ្ងៃ។ ការចែកម៉ោងធ្វើការក្នុងរយៈពេលក្រៅពីសប្តាហ៍ កុំឱ្យថេរវេលាធ្វើការជាមធ្យមគិតតាមចំនួនសប្តាហ៍។ ចំពោះមុខរបរខ្លះ អាចបន្ថែមយ៉ាងច្រើនពីរម៉ោងលើថិរវេលាប្រាំបីម៉ោងក្នុងមួយថ្ងៃដើម្បីជាពេលបញ្ចូលខ្លួននៅកន្លែងធ្វើការ។

យោង៖ មាត្រា 137 និង 194 និង 141 និង 196 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2365, 'candidates_token_count': 657, 'total_token_count': 3022}
SELECTED SOURCES

- ច្បាប់ស្តីពីការងារ, មាត្រា 137 (1231-article-138)
ក្នុងគ្រឹះស្ថានប្រភេទណាក៏ដោយ ទោះបីគ្រឹះស្ថាននោះមានលក្ខណៈជាការសិក្សាវជ្ជាជីវៈ ឬកិច្ចកុសល ព្រមទាំងនៅក្នុងមុខវិជ្ជាជីវៈសេរីក៏ដោយ ថេរវេលាធ្វើការពេញលេញនៃកម្មករនិយោជិតទាំងពីរភេទមិនត្រូវឱ្យលើសពី ប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ឬសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍ឡើយ ៖
- ច្បាប់ស្តីពីការងារ, មាត្រា 194 (1231-article-195)
ថិរវេលាធម្មតានៃការងារកម្មករនិយោជិតក្នុងចំការត្រូវបានគិត ប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ឬសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍ ៕ ថិរវេលាធ្វើការធម្មតានេះ អាចឱ្យធ្វើការរហូតដល់ប្រាំបួនម៉ោងក្នុងមួយថ្ងៃបានដែរចំពោះកម្មករនិយោជិតប្រភេទខ្លះ ប៉ុន្តែមិនត្រូវឱ្យលើសពីសែសិបប្រាំបីម៉ោង ក្នុងមួយសប្តាហ៍ ៕
- ច្បាប់ស្តីពីការងារ, មាត្រា 141 (1231-article-142)
ប្រកាស ក្រសួងទទួលបន្ទុកវិស័យការងារ នឹងកំណត់ជាពិសេសដូចតទៅនេះ :
១- ការចែកម៉ោងធ្វើការក្នុងសប្តាហ៍ដែលត្រូវធ្វើការតែ៤៨ម៉ោង ដើម្បីឱ្យបានសម្រាកនៅពេលរសៀលថ្ងៃសៅរ៍ ឬបែបបទផ្សេងទៀតដូចគ្នា ប៉ុន្តែការបន្ថែមលើពេលវេលាធម្មតា មិនត្រូវឱ្យលើសពីមួយម៉ោងក្នុងមួយថ្ងៃ ៖
២- ការចែកម៉ោងធ្វើការក្នុងរយៈពេលក្រៅពីសប្តាហ៍ កុំឱ្យថេរវេលាធ្វើការជាមធ្យមគិតតាមចំនួនសប្ត
- ច្បាប់ស្តីពីការងារ, មាត្រា 196 (1231-article-197)
ចំពោះមុខរបរខ្លះ អាចបន្ថែមយ៉ាងច្រើនពីរម៉ោងលើថិរវេលាប្រាំបីម៉ោងក្នុងមួយថ្ងៃដើម្បីជាពេលបញ្ចូលខ្លួននៅកន្លែងធ្វើការ ៕ បញ្ជីមុខរបរទាំងនេះ ត្រូវកំណត់ដោយ ប្រកាសក្រសួងទទួលបន្ទុកវិស័យការងារ ៕ ក្នុងរយៈពេលពីរម៉ោង ដែលសល់រាប់បញ្ចូលខ្លួននៅកន្លែងធ្វើការនេះ កម្មករនិយោជិតមិនអាចត្រូវបានគេបង្ខំឱ្យធ្វើការអ្វីឡើយ ហើយអាចប្រើប្រាស់ពេលវេលានេះបានដោយសេរី
េបង្ខំឱ្យធ្វើការអ្វីឡើយ ហើយអាចប្រើប្រាស់ពេលវេលានេះបានដោយសេរី ៕

QUESTION: តាមច្បាប់ស្តីពីការងារ តើរយៈពេលធ្វើការអតិបរមាក្នុងមួយសប្តាហ៍មានប៉ុន្មានម៉ោង?
Total answer pipeline: 19.94 s
Retrieval search: 0.52 s
Article selection 1: 5.74 s | prompt 6639 bytes | usage {'prompt_token_count': 2379, 'candidates_token_count': 11, 'total_token_count': 2390}
Article selection 2: 5.31 s | prompt 6590 bytes | usage {'prompt_token_count': 2296, 'candidates_token_count': 6, 'total_token_count': 2302}
LLM answer 3: 8.36 s | prompt 7082 bytes | usage {'prompt_token_count': 2316, 'candidates_token_count': 61, 'total_token_count': 2377}
Context preparation and validation: 0.01 s
ANSWER
រយៈពេលធ្វើការអតិបរមាក្នុងមួយសប្តាហ៍គឺ ៤៨ម៉ោង។

យោង៖ មាត្រា 194 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2316, 'candidates_token_count': 61, 'total_token_count': 2377}
SELECTED SOURCES

- ច្បាប់ស្តីពីការងារ, មាត្រា 194 (1231-article-195)
ថិរវេលាធម្មតានៃការងារកម្មករនិយោជិតក្នុងចំការត្រូវបានគិត ប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ឬសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍ ៕ ថិរវេលាធ្វើការធម្មតានេះ អាចឱ្យធ្វើការរហូតដល់ប្រាំបួនម៉ោងក្នុងមួយថ្ងៃបានដែរចំពោះកម្មករនិយោជិតប្រភេទខ្លះ ប៉ុន្តែមិនត្រូវឱ្យលើសពីសែសិបប្រាំបីម៉ោង ក្នុងមួយសប្តាហ៍ ៕

QUESTION: តើកម្មការិនីមានសិទ្ធិឈប់សម្រាកលំហែមាតុភាពរយៈពេលប៉ុន្មានថ្ងៃ?
Total answer pipeline: 25.69 s
Retrieval search: 0.53 s
Article selection 1: 6.24 s | prompt 6992 bytes | usage {'prompt_token_count': 2498, 'candidates_token_count': 11, 'total_token_count': 2509}
Article selection 2: 6.04 s | prompt 6747 bytes | usage {'prompt_token_count': 2418, 'candidates_token_count': 16, 'total_token_count': 2434}
Article selection 3: 5.37 s | prompt 6309 bytes | usage {'prompt_token_count': 2275, 'candidates_token_count': 11, 'total_token_count': 2286}
LLM answer 4: 7.51 s | prompt 5667 bytes | usage {'prompt_token_count': 1858, 'candidates_token_count': 65, 'total_token_count': 1923}
Context preparation and validation: 0.01 s
ANSWER
កម្មការិនីមានសិទ្ធិឈប់សម្រាកលំហែមាតុភាពចំនួន ៩០ថ្ងៃ។

យោង៖ មាត្រា 40 នៃច្បាប់ស្តីពីលក្ខន្តិកៈមន្ត្រីរាជការ នៃក្រុមនីតិប្បញ្ញត្តិ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1858, 'candidates_token_count': 65, 'total_token_count': 1923}
SELECTED SOURCES

- ច្បាប់ស្តីពីលក្ខន្តិកៈមន្ត្រីរាជការ នៃក្រុមនីតិប្បញ្ញត្តិ, មាត្រា 40 (1008-article-40)
អ្នករាជការមានសិទ្ធិឈប់សម្រាកប្រចាំឆ្នាំចំនួន ១៥ថ្ងៃ បន្ថែមពីលើថ្ងៃឈប់ សម្រាកដែលកំណត់ដោយរាជរដ្ឋាភិបាល ។
អ្នករាជការនារី មានសិទ្ធិឈប់សម្រាកលំហែមាតុភាពចំនួន ៩០ថ្ងៃ ។
អ្នករាជការដែលមានជម្ងឺអាចត្រូវបានអនុញ្ញាតច្បាប់ឱ្យឈប់សម្រាកពីការងារ ។

QUESTION: តើនិយោជកមានសិទ្ធិដាក់ពិន័យកម្មករនិយោជិតជាប្រាក់ដែរឬទេ?
Total answer pipeline: 19.46 s
Retrieval search: 0.51 s
Article selection 1: 6.39 s | prompt 6892 bytes | usage {'prompt_token_count': 2419, 'candidates_token_count': 26, 'total_token_count': 2445}
Article selection 2: 5.50 s | prompt 6762 bytes | usage {'prompt_token_count': 2357, 'candidates_token_count': 9, 'total_token_count': 2366}
LLM answer 3: 7.06 s | prompt 4295 bytes | usage {'prompt_token_count': 1302, 'candidates_token_count': 83, 'total_token_count': 1385}
Context preparation and validation: 0.00 s
ANSWER
និយោជកមិនត្រូវធ្វើការពិន័យជាប្រាក់ ឬដាក់ទោសវិន័យមួយជាន់ទៀតចំពោះកំហុសដដែលៗតែមួយ។

យោង៖ មាត្រា 28 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1302, 'candidates_token_count': 83, 'total_token_count': 1385}
SELECTED SOURCES

- ច្បាប់ស្តីពីការងារ, មាត្រា 28 (1231-article-28)
និយោជកមិនត្រូវធ្វើការពិន័យជាប្រាក់ ឬដាក់ទោសវិន័យមួយជាន់ទៀតចំពោះកំហុសដដែលៗតែមួយ ។ ការពិន័យជាប្រាក់មានន័យថា វិធានការទាំងឡាយដែលនាំឱ្យមានការកាត់បន្ថយប្រាក់ឈ្នួលរបស់កម្មករនិយោជិត ដែលត្រូវទទួលបានជាធម្មតាដោយការពេញចិត្តធ្វើការនេះ ។

QUESTION: តើរយៈពេលសាកល្បងការងារអតិបរមាសម្រាប់និយោជិតធម្មតាមានប៉ុន្មានខែ?
Total answer pipeline: 19.02 s
Retrieval search: 0.48 s
Article selection 1: 5.33 s | prompt 6819 bytes | usage {'prompt_token_count': 2370, 'candidates_token_count': 7, 'total_token_count': 2377}
Article selection 2: 5.66 s | prompt 6935 bytes | usage {'prompt_token_count': 2445, 'candidates_token_count': 7, 'total_token_count': 2452}
LLM answer 3: 7.53 s | prompt 6276 bytes | usage {'prompt_token_count': 1971, 'candidates_token_count': 65, 'total_token_count': 2036}
Context preparation and validation: 0.01 s
ANSWER
រយៈពេលសាកល្បងការងារអតិបរមាសម្រាប់និយោជិតធម្មតាគឺមួយខែ។

យោង៖ មាត្រា 73 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1971, 'candidates_token_count': 65, 'total_token_count': 2036}
SELECTED SOURCES

- ច្បាប់ស្តីពីការងារ, មាត្រា 73 (1231-article-69)
ការចុះកិច្ចសន្យាសាកល្បង មិនអាចមានថិរវេលាលើសកាលបរិច្ឆេទចាំបាច់សំរាប់
ឱ្យនិយោជកពិនិត្យវិជ្ជាជីវៈនៃកម្មករនិយោជិត ហើយនិងសំរាប់កម្មករនិយោជិតស្គាល់យ៉ាងច្បាស់
នូវលក្ខ័ណ្ឌនៃការព្យួរការងារដែលគេផ្តល់ឱ្យនោះឡើយ ៕ ទោះបីយ៉ាងណាក៏ដោយ ក៏ការ
ចុះកិច្ចសន្យាសាកល្បងការងារមិនអាចមានថិរវេលាលើសពីបីខែទេចំពោះនិយោជិត ពីរខែ
ចំពោះកម្មករកម្រិតបច្ចេកទេស និងមួយខែចំពោះកម្មករធម្មតា ៕
សោហ៊ុយធ្វើដំណើររបស់កម្មករនិយោជិតសាកល្បង ដែលត្រូវធ្វើការឆ្ង
៕
សោហ៊ុយធ្វើដំណើររបស់កម្មករនិយោជិតសាកល្បង ដែលត្រូវធ្វើការឆ្ងាយពីលំនៅ
ធម្មតា ត្រូវនៅក្នុងបន

QUESTION: តាមច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015) តើអាយុអប្បបរមាសម្រាប់បណ្ណបើកបរប្រភេទ ខ មានប៉ុន្មានឆ្នាំ?
Total answer pipeline: 22.23 s
Retrieval search: 0.48 s
Article selection 1: 5.87 s | prompt 6888 bytes | usage {'prompt_token_count': 2605, 'candidates_token_count': 9, 'total_token_count': 2614}
Article selection 2: 5.56 s | prompt 6864 bytes | usage {'prompt_token_count': 2527, 'candidates_token_count': 8, 'total_token_count': 2535}
LLM answer 3: 10.30 s | prompt 6895 bytes | usage {'prompt_token_count': 2369, 'candidates_token_count': 103, 'total_token_count': 2472}
Context preparation and validation: 0.02 s
ANSWER
តាមច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015) អាយុអប្បបរមាសម្រាប់បណ្ណបើកបរប្រភេទ ខ គឺ ១៨ ឆ្នាំ។

យោង៖ មាត្រា 41 នៃច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015)។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2369, 'candidates_token_count': 103, 'total_token_count': 2472}
SELECTED SOURCES

- ច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015), មាត្រា 41 (148-article-41)
មន្ត្រីក្រសួងសាធារណការ និងដឹកជញ្ជូន ៖
២- ជនពិការមានសិទ្ធិបើកបរយានយន្តពិសេសសម្រាប់តែជនពិការ និងកែច្នៃនៃកាតចេញបណ្ណបើកបរសម្រាប់ជនពិការ ត្រូវកំណត់ដោយប្រកាសរបស់រដ្ឋមន្ត្រីក្រសួងសាធារណការ និងដឹកជញ្ជូន ៖
៣- អាយុអ្នកបើកបរត្រូវកំណត់តាមប្រភេទបណ្ណបើកបរ ដូចខាងក្រោម ៖
- អាយុ ១៦ (ដប់ប្រាំមួយ) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ ក១
- អាយុ ១៨ (ដប់ប្រាំបី) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ ក២ និង ខ
- អាយុ ២២ (ម្ភៃពីរ) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ គ និង ឃ១
- អាយុ ២៤ (ម្ភៃប
- អាយុ ២២ (ម្ភៃពីរ) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ គ និង ឃ១
- អាយុ

QUESTION: តើការប្រើប្រាស់ផ្លាកលេខរថយន្តក្លែងក្លាយត្រូវផ្តន្ទាទោសដូចម្តេច?
Total answer pipeline: 37.14 s
Retrieval search: 0.53 s
Article selection 1: 6.02 s | prompt 6639 bytes | usage {'prompt_token_count': 2486, 'candidates_token_count': 13, 'total_token_count': 2499}
Article selection 2: 6.23 s | prompt 6742 bytes | usage {'prompt_token_count': 2501, 'candidates_token_count': 14, 'total_token_count': 2515}
Article selection 3: 5.59 s | prompt 5941 bytes | usage {'prompt_token_count': 2212, 'candidates_token_count': 15, 'total_token_count': 2227}
LLM answer 4: 18.76 s | prompt 5642 bytes | usage {'prompt_token_count': 1986, 'candidates_token_count': 275, 'total_token_count': 2261}
Context preparation and validation: 0.01 s
ANSWER
ការប្រើប្រាស់ផ្លាកលេខរថយន្តក្លែងក្លាយត្រូវផ្តន្ទាទោសតាមបទប្បញ្ញត្តិមាត្រា ៦៣០ នៃក្រមព្រហ្មទណ្ឌ។ ការប្រើប្រាស់លិខិតបញ្ជាក់មិនពិត ឬក្លែងក្លាយត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែ ទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀល ទៅ ២.០០០.០០០ រៀល។

យោង៖ មាត្រា 77 នៃច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015)។ មាត្រា 636 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1986, 'candidates_token_count': 275, 'total_token_count': 2261}
SELECTED SOURCES

- ច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015), មាត្រា 77 (148-article-76)
ជនណាបើកបរយានជិះ ដោយប្រើប្រាស់ប័ណ្ណបើកបរ ប័ណ្ណសម្គាល់យានជិះ ផ្លាកលេខ សម្គាល់យានជិះ ឬលិខិតអនុញ្ញាតផ្សេងៗដោយដឹងថាជារបស់ក្លែងក្លាយ ត្រូវផ្តន្ទាទោសតាម បទប្បញ្ញត្តិមាត្រា ៦៣០ (បទប្រើប្រាស់ឯកសារសាធារណៈក្លែង) នៃក្រមព្រហ្មទណ្ឌ ៖
- ក្រមព្រហ្មទណ្ឌ, មាត្រា 636 (core-Criminal Code-636)
ការប្រើប្រាស់លិខិតបញ្ជាក់មិនពិត ឬក្លែងក្លាយ ឬវិញ្ញាបនបត្រមិនពិត ឬ ក្លែងក្លាយ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និងពិន័យ ជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល ។

QUESTION: តាមច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក តើអ្នកបើកបរត្រូវរក្សាគម្លាតពីយានយន្តខាងមុខយ៉ាងដូចម្តេច?
Total answer pipeline: 21.49 s
Retrieval search: 0.53 s
Article selection 1: 6.07 s | prompt 6859 bytes | usage {'prompt_token_count': 2565, 'candidates_token_count': 7, 'total_token_count': 2572}
Article selection 2: 5.67 s | prompt 6808 bytes | usage {'prompt_token_count': 2490, 'candidates_token_count': 6, 'total_token_count': 2496}
LLM answer 3: 9.21 s | prompt 2597 bytes | usage {'prompt_token_count': 787, 'candidates_token_count': 142, 'total_token_count': 929}
Context preparation and validation: 0.01 s
ANSWER
អ្នកបើកបរត្រូវរក្សាទុកចន្លោះសុវត្ថិភាពគ្រប់គ្រាន់ដើម្បីជៀសវាងការបុកប៉ះទង្គិច នៅពេលដែលយានយន្តខាងមុខបន្ថយល្បឿន ឬឈប់ដោយចៃដន្យ។

យោង៖ មាត្រា 18 នៃច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015)។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 787, 'candidates_token_count': 142, 'total_token_count': 929}
SELECTED SOURCES

- ច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015), មាត្រា 18 (148-article-18)
យានយន្តដែលធ្វើចរាចរណ៍នៅពីក្រោយយានយន្តមួយផ្សេងទៀត ត្រូវរក្សាទុកចន្លោះសុវត្ថិភាព
គ្រប់គ្រាន់ដើម្បីជៀសវាងការបុកប៉ះទង្គិច នៅពេលដែលយានយន្តខាងមុខបន្ថយល្បឿន ឬឈប់ដោយ
ចៃដន្យ ៖ ចន្លោះសុវត្ថិភាពសម្រាប់យានយន្តគ្រប់ប្រភេទដែលធ្វើចរាចរណ៍នៅលើផ្លូវថ្នល់ ត្រូវកំណត់
ដោយប្រកាសរបស់រដ្ឋមន្ត្រីក្រសួងសាធារណការ និងដឹកជញ្ជូន ៖

QUESTION: តាមក្រមព្រហ្មទណ្ឌ តើបទឃាតកម្មដោយចេតនាដែលគ្មានស្ថានទម្ងន់ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារប៉ុន្មានឆ្នាំ?
Total answer pipeline: 20.43 s
Retrieval search: 0.67 s
Article selection 1: 5.77 s | prompt 6496 bytes | usage {'prompt_token_count': 2439, 'candidates_token_count': 11, 'total_token_count': 2450}
Article selection 2: 5.68 s | prompt 6538 bytes | usage {'prompt_token_count': 2438, 'candidates_token_count': 7, 'total_token_count': 2445}
LLM answer 3: 8.31 s | prompt 4919 bytes | usage {'prompt_token_count': 1645, 'candidates_token_count': 107, 'total_token_count': 1752}
Context preparation and validation: 0.00 s
ANSWER
បទឃាតកម្មដោយចេតនាដែលគ្មានស្ថានទម្ងន់ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១០ ឆ្នាំ ទៅ ១៥ ឆ្នាំ។

យោង៖ មាត្រា 199 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1645, 'candidates_token_count': 107, 'total_token_count': 1752}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 199 (core-Criminal Code-199)
អំពើសម្លាប់មនុស្សដោយចេតនា ដោយប្រើអាវុធ ឬមិនប្រើអាវុធ ដោយគ្មានស្ថានទម្ងន់ណាមួយដូចបានកំណត់ក្នុងមាត្រា ២០០ (បទឃាតកម្មគិតទុកជាមុន) ដល់មាត្រា ២០៥ (បទឃាតកម្មដោយមានទារុណកម្ម អំពើឃោរឃៅ ឬអំពើរំលោភសេពសន្ថវៈ) នៃក្រមនេះ គឺជាឃាតកម្ម ។
ឃាតកម្មត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១០ (ដប់) ឆ្នាំ ទៅ ១៥ (ដប់ប្រាំ) ឆ្នាំ ។

QUESTION: តាមក្រមព្រហ្មទណ្ឌ តើបទមនុស្សឃាតដោយអចេតនាត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារប៉ុន្មានឆ្នាំ?
Total answer pipeline: 21.30 s
Retrieval search: 0.62 s
Article selection 1: 5.65 s | prompt 6680 bytes | usage {'prompt_token_count': 2476, 'candidates_token_count': 9, 'total_token_count': 2485}
Article selection 2: 5.52 s | prompt 6536 bytes | usage {'prompt_token_count': 2474, 'candidates_token_count': 7, 'total_token_count': 2481}
LLM answer 3: 9.50 s | prompt 6620 bytes | usage {'prompt_token_count': 2302, 'candidates_token_count': 88, 'total_token_count': 2390}
Context preparation and validation: 0.01 s
ANSWER
បទមនុស្សឃាតដោយអចេតនាត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ឆ្នាំ ទៅ ៣ ឆ្នាំ។

យោង៖ មាត្រា 207 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2302, 'candidates_token_count': 88, 'total_token_count': 2390}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 207 (core-Criminal Code-207)
បទមនុស្សឃាតដោយអចេតនា គឺជាអំពើបណ្តាលឱ្យស្លាប់អ្នកដទៃដោយ :
១-ការធេ្វសប្រហែស ការមិនប្រុងប្រយ័ត្ន ឬការខ្ជីខ្ជា ។
២-ការបំពានលើកាតព្វកិច្ចសន្តិសុខ ឬកាតព្វកិច្ចប្រុងប្រយ័ត្នដែលច្បាប់តម្រូវ ។
បទមនុស្សឃាតដោយអចេតនា ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ឆ្នាំ ទៅ ៣ (បី) ឆ្នាំ និងពិន័យជាប្រាក់ពី ២.០០០.០០០ (ពីរលាន) រៀល ទៅ ៦.០០០.០០០ (ប្រាំមួយលាន) រៀល ។

QUESTION: តាមក្រមព្រហ្មទណ្ឌ តើបទលួចធម្មតាដែលគ្មានស្ថានទម្ងន់ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារប៉ុន្មានឆ្នាំ?
Total answer pipeline: 17.65 s
Retrieval search: 0.59 s
Article selection 1: 5.61 s | prompt 6484 bytes | usage {'prompt_token_count': 2483, 'candidates_token_count': 7, 'total_token_count': 2490}
Article selection 2: 5.50 s | prompt 6647 bytes | usage {'prompt_token_count': 2465, 'candidates_token_count': 6, 'total_token_count': 2471}
LLM answer 3: 5.94 s | prompt 2023 bytes | usage {'prompt_token_count': 603, 'candidates_token_count': 93, 'total_token_count': 696}
Context preparation and validation: 0.00 s
ANSWER
បទលួចធម្មតាដែលគ្មានស្ថានទម្ងន់ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ៦ ខែ ទៅ ៣ ឆ្នាំ។

យោង៖ មាត្រា 356 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 603, 'candidates_token_count': 93, 'total_token_count': 696}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 356 (core-Criminal Code-356)
អំពើលួច ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ៦ (ប្រាំមួយ) ខែ ទៅ ៣ (បី) ឆ្នាំ និង ពិន័យជាប្រាក់ពី ១.០០០.០០០ (មួយលាន) រៀល ទៅ ៦.០០០.០០០ (ប្រាំមួយ លាន) រៀល ។

QUESTION: តើការទិញទ្រព្យសម្បត្តិដោយដឹងថាបានមកពីអំពើចោរកម្មជាបទល្មើសអ្វី?
Total answer pipeline: 36.32 s
Retrieval search: 0.90 s
Article selection 1: 6.27 s | prompt 7061 bytes | usage {'prompt_token_count': 2580, 'candidates_token_count': 15, 'total_token_count': 2595}
Article selection 2: 5.89 s | prompt 6989 bytes | usage {'prompt_token_count': 2569, 'candidates_token_count': 11, 'total_token_count': 2580}
Article selection 3: 5.61 s | prompt 6032 bytes | usage {'prompt_token_count': 2203, 'candidates_token_count': 11, 'total_token_count': 2214}
LLM answer 4: 17.64 s | prompt 3856 bytes | usage {'prompt_token_count': 1247, 'candidates_token_count': 290, 'total_token_count': 1537}
Context preparation and validation: 0.01 s
ANSWER
ការទិញទ្រព្យសម្បត្តិដោយដឹងថាបានមកពីអំពើចោរកម្ម គឺជាអំពើទទួលផលចោរកម្ម ដែលត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ២ ឆ្នាំ ទៅ ៥ ឆ្នាំ និងពិន័យជាប្រាក់ពី ៤.០០០.០០០ រៀល ទៅ ១០.០០០.០០០ រៀល។ បទល្មើសទទួលផលចោរកម្ម ត្រូវប្រដូចជាបទល្មើសដែលជាប្រភពនៃទ្រព្យសម្បត្តិដែលទទួលលាក់បំបាំង។

យោង៖ មាត្រា 399 និង 89 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1247, 'candidates_token_count': 290, 'total_token_count': 1537}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 399 (core-Criminal Code-399)
អំពើទទួលផលចោរកម្ម គឺជាអំពើទទួល លាក់បំបាំង រក្សាទុក ឬបញ្ជូនវត្ថុ អ្វីមួយ ដោយដឹងថាវត្ថុនោះបានមកពីបទឧក្រិដ្ឋ ឬបទមជ្ឈិម ។
ត្រូវចាត់ទុកជាអំពើទទួលផលចោរកម្មផងដែរ :
១-អំពើធ្វើជាអន្តរការីដើម្បីបញ្ជូនវត្ថុអ្វីមួយ ដោយដឹងថារបស់នោះបានមកពី បទឧក្រិដ្ឋ ឬបទមជ្ឈិម ។
២-អំពើដែលបានទទួលផលពីផលនៃបទឧក្រិដ្ឋ ឬបទមជ្ឈិម ដោយបានដឹង ហេតុការណ៍ច្បាស់ ។
- ក្រមព្រហ្មទណ្ឌ, មាត្រា 89 (core-Criminal Code-89)
ដើម្បីអនុវត្តបទប្បញ្ញត្តិស្តីពីការមិនរាងចាល បទលួច បទរំលោភលើទំនុកចិត្ត និងបទឆបោក ត្រូវចាត់ទុកថាជាបទល្មើសដូចគ្នាដដែល ។
បទល្មើសទទួលផលចោរកម្ម ត្រូវប្រដូចជាបទល្មើសដែលជាប្រភពនៃទ្រព្យសម្បត្តិដែលទទួលលាក់បំបាំង ។
បទល្មើសសំអាតប្រាក់ ត្រូវប្រដូចជាបទល្មើសដែលការសំអាតប្រាក់នេះបានសម្រេច ។

QUESTION: តើការលួចថតសំឡេងសន្ទនាឯកជនរបស់អ្នកដទៃដោយគ្មានការយល់ព្រមជាបទល្មើសដែរឬទេ?
Total answer pipeline: 45.36 s
Retrieval search: 0.80 s
Article selection 1: 5.65 s | prompt 7069 bytes | usage {'prompt_token_count': 2540, 'candidates_token_count': 11, 'total_token_count': 2551}
Article selection 2: 6.06 s | prompt 6676 bytes | usage {'prompt_token_count': 2433, 'candidates_token_count': 11, 'total_token_count': 2444}
Article selection 3: 4.81 s | prompt 4695 bytes | usage {'prompt_token_count': 1690, 'candidates_token_count': 11, 'total_token_count': 1701}
LLM answer 4: 28.02 s | prompt 5423 bytes | usage {'prompt_token_count': 1790, 'candidates_token_count': 472, 'total_token_count': 2262}
Context preparation and validation: 0.01 s
ANSWER
ការលួចថតសំឡេងសន្ទនាឯកជនរបស់អ្នកដទៃដោយគ្មានការយល់ព្រម គឺជាបទល្មើស តាម្រូវនឹងមាត្រា ៣០១ នៃក្រមព្រហ្មទណ្ឌ និងមាត្រា ៩៦ នៃច្បាប់ស្តីពីទូរគមនាគមន៍។ ការលួចថតសំឡេងសន្ទនាឯកជនដោយគ្មានការយល់ព្រម ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែ ទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀល ទៅ ២.០០០.០០០ រៀល។ ការលួចថតសំឡេងសន្ទនាឯកជនដោយគ្មានការយល់ព្រម ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែ ទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀល ទៅ ២.០០០.០០០ រៀល។

យោង៖ មាត្រា 301 នៃក្រមព្រហ្មទណ្ឌ។ មាត្រា 96 នៃច្បាប់ស្តីពីទូរគមនាគមន៍។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1790, 'candidates_token_count': 472, 'total_token_count': 2262}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 301 (core-Criminal Code-301)
អំពើស្តាប់ ឬថតសំដីដែលនិយាយជាឯកជន ឬជាការសំងាត់ ដោយគ្មានការ យល់ព្រមពីបុគ្គលដែលមានការពាក់ព័ន្ធនោះ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល លើកលែងតែករណីដែលច្បាប់អនុញ្ញាត ។
ត្រូវបានសន្មតជាការព្រមព្រៀង ប្រសិនបើបុគ្គលដែលពាក់ព័ន្ធនេះបានទទួល ដំណឹងអំពីការស្តាប់ ឬថតហើយ បុគ្គលនោះមិនបានជំទាស់ទេនោះ ។
- ច្បាប់ស្តីពីទូរគមនាគមន៍, មាត្រា 96 (132-article-95)
ការលួចស្កាត់ឬការលួចថតការសន្ទនា ដោយប្រើប្រាស់ប្រព័ន្ធទូរគមនាគមន៍ដោយបុគ្គលដែលពុំមែនជាភាគីនៃការសន្ទនា ត្រូវផ្ដន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០ ០០០ (មួយសែន) រៀល ទៅ ២ ០០០ ០០០ (ពីរលាន) រៀល ៕
បទប្បញ្ញត្តិនៃខាងលើនេះ មិនត្រូវយកមកអនុវត្តទេ ក្នុងករណីដែលការស្កាត់ ឬការថតការសន្ទនានោះ ធ្វើឡើងដោយមានការយល់ព្រមពីបុគ្គលដែលពាក់ព័ន្ធ ឬដោយមានការអនុញ្ញាតពីអាជ្ញាធរជម្រុះ ៕
ត្រូវផ្ដន្ទាទោសដូចគ្នាចំពោះការផ
ារអនុញ្ញាតពីអាជ្ញាធរជម្រុះ ៕
ត្រូវផ្ដន្ទាទោសដូចគ្នាចំពោះការផ្សព្វផ្សាយខ្លឹម

QUESTION: តើការថតរូបអ្នកដទៃនៅទីកន្លែងឯកជនដោយគ្មានការយល់ព្រមជាបទល្មើសដែរឬទេ?
Total answer pipeline: 28.42 s
Retrieval search: 0.71 s
Article selection 1: 6.40 s | prompt 6708 bytes | usage {'prompt_token_count': 2392, 'candidates_token_count': 13, 'total_token_count': 2405}
Article selection 2: 5.28 s | prompt 6638 bytes | usage {'prompt_token_count': 2413, 'candidates_token_count': 7, 'total_token_count': 2420}
LLM answer 3: 16.02 s | prompt 7088 bytes | usage {'prompt_token_count': 2357, 'candidates_token_count': 207, 'total_token_count': 2564}
Context preparation and validation: 0.01 s
ANSWER
ការថតរូបអ្នកដទៃនៅទីកន្លែងឯកជនដោយគ្មានការយល់ព្រម គឺជាបទល្មើស ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែ ទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀល ទៅ ២.០០០.០០០ រៀល លើកលែងតែករណីដែលច្បាប់អនុញ្ញាត។

យោង៖ មាត្រា 302 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2357, 'candidates_token_count': 207, 'total_token_count': 2564}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 302 (core-Criminal Code-302)
អំពើថតរូបភាពនៃបុគ្គលនៅក្នុងទីកន្លែងឯកជន ដោយគ្មានការព្រមព្រៀងពី បុគ្គលនេះទេ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និង ពិន័យជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល លើកលែងតែករណីដែលច្បាប់អនុញ្ញាត ។
ត្រូវបានសន្មតជាការព្រមព្រៀង ប្រសិនបើបុគ្គលដែលពាក់ព័ន្ធនេះបានទទួល ដំណឹងអំពីការថតហើយ បុគ្គលនេះមិនបានជំទាស់ទេនោះ ។

QUESTION: តើការការពារខ្លួនស្របច្បាប់ត្រូវបំពេញលក្ខខណ្ឌអ្វីខ្លះតាមក្រមព្រហ្មទណ្ឌ?
Total answer pipeline: 36.89 s
Retrieval search: 0.65 s
Article selection 1: 6.72 s | prompt 7041 bytes | usage {'prompt_token_count': 2506, 'candidates_token_count': 14, 'total_token_count': 2520}
Article selection 2: 6.11 s | prompt 7048 bytes | usage {'prompt_token_count': 2524, 'candidates_token_count': 11, 'total_token_count': 2535}
Article selection 3: 4.44 s | prompt 4883 bytes | usage {'prompt_token_count': 1740, 'candidates_token_count': 11, 'total_token_count': 1751}
LLM answer 4: 18.96 s | prompt 5616 bytes | usage {'prompt_token_count': 1772, 'candidates_token_count': 301, 'total_token_count': 2073}
Context preparation and validation: 0.01 s
ANSWER
ការការពារខ្លួនស្របច្បាប់ត្រូវមានលក្ខខណ្ឌ៖ បទល្មើសត្រូវចាត់ទុកថាត្រឹមត្រូវដោយការចាំបាច់ដើម្បីការពារខ្លួន ការពារអ្នកដទៃ ឬការពារទ្រព្យសម្បត្តិ ប្រឈមមុខនឹងការឈ្លានពានមួយដែលមិនត្រឹមត្រូវ បទល្មើស និងការឈ្លានពានត្រូវតែកើតឡើងក្នុងពេលជាមួយគ្នា ហើយគ្មានវិសមាមាត្ររវាងមធ្យោបាយការពារដែលប្រើប្រាស់ និងទម្ងន់នៃការឈ្លានពាន។

យោង៖ មាត្រា 33 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1772, 'candidates_token_count': 301, 'total_token_count': 2073}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 33 (core-Criminal Code-33)
បុគ្គលណាដែលប្រព្រឹត្តបទល្មើសក្នុងសភាពការពារស្របច្បាប់ មិនទទួលខុសត្រូវព្រហ្មទណ្ឌទេ ។
ការការពារស្របច្បាប់ ត្រូវមានលក្ខខណ្ឌដូចខាងក្រោមនេះ :
-បទល្មើសត្រូវចាត់ទុកថាត្រឹមត្រូវដោយការចាំបាច់ដើម្បីការពារខ្លួន ការពារអ្នកដទៃ ឬការពារទ្រព្យសម្បត្តិប្រឈមមុខនឹងការឈ្លានពានមួយដែលមិនត្រឹមត្រូវ
-បទល្មើស និងការឈ្លានពាន ត្រូវតែកើតឡើងក្នុងពេលជាមួយគ្នា និង
-គ្មានវិសមាមាត្រ រវាងមធ្យោបាយការពារដែលប្រើប្រាស់ និងទម្ងន់នៃការឈ្លានពាន ។

QUESTION: តើប្រជាពលរដ្ឋមានសិទ្ធិវាយដំចោរដែលត្រូវបានចាប់ខ្លួនរួចហើយដែរឬទេ?
Total answer pipeline: 24.44 s
Retrieval search: 0.73 s
Article selection 1: 6.47 s | prompt 6931 bytes | usage {'prompt_token_count': 2500, 'candidates_token_count': 11, 'total_token_count': 2511}
Article selection 2: 5.90 s | prompt 6834 bytes | usage {'prompt_token_count': 2500, 'candidates_token_count': 16, 'total_token_count': 2516}
Article selection 3: 5.50 s | prompt 6203 bytes | usage {'prompt_token_count': 2212, 'candidates_token_count': 15, 'total_token_count': 2227}
LLM answer 4: 5.82 s | prompt 7143 bytes | usage {'prompt_token_count': 2373, 'candidates_token_count': 5, 'total_token_count': 2378}
Context preparation and validation: 0.01 s
ANSWER
🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។

សូមសរសេរសំណួរឡើងវិញជាភាសាខ្មែរ ឬបន្ថែមព័ត៌មានលម្អិត ដូចជា៖

- ឈ្មោះច្បាប់
- លេខមាត្រា
- ប្រធានបទច្បាប់
SUFFICIENT EVIDENCE
False
MODEL USAGE
{}
RAW MODEL RESPONSES
ARTICLE SELECTION
{"source_ids":[3,2,1]}
ARTICLE SELECTION
{"source_ids":[3,4,6,8,10]}
ARTICLE SELECTION
{"source_ids":[1,2,3,4,8]}
LLM ANSWER
{"claims":[]}
RETRIEVED CONTEXT
ប្រភព 1: រដ្ឋធម្មនុញ្ញ
មាត្រា: 38
ច្បាប់រ៉ាប់រងមិនឲ្យមានការរំលោភបំពានលើរូបរាងកាយបុគ្គលណាមួយឡើយ ។
ច្បាប់ការពារជីវិត កិត្តិយស និងសេចក្តីថ្លៃថ្នូររបស់ប្រជាពលរដ្ឋ ។ ការចោទប្រកាន់ ការចាប់ខ្លួន ការឃាត់ខ្លួន ឬការឃុំខ្លួនជនណាមួយ នឹងអាចធ្វើទៅកើត លុះត្រាតែអនុវត្តត្រឹមត្រូវតាម បញ្ញត្តិច្បាប់ ។
ការបង្ខិតបង្ខំ ការធ្វើបាបលើរូបរាងកាយ ឬប្រព្រឹត្តិកម្មណាមួយ ដែលបន្ថែមទម្ង

---

ប្រភព 2: ច្បាប់ស្តីពីក្រមនីតិវិធីព្រហ្មទណ្ឌ នៃព្រះរាជាណាចក្រកម្ពុជា
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 196
ដីកាបង្គាប់ឱ្យចាប់ខ្លួនអាចត្រូវបានចេញទៅលើជនត្រូវចោទ ឬបុគ្គលណាម្នាក់ដែលមានតម្រុយ ពិរុទ្ធភាព ។
ចៅក្រមស៊ើបសួរ នឹងអាចចេញដីកាបង្គាប់ឱ្យចាប់ខ្លួនបាន លុះត្រាតែ ៖
១- បទល្មើសដែលចោទប្រកាន់ ជាបទឧក្រិដ្ឋ ឬបទមជ្ឈិម ដែលត្រូវផ្តន្ទាទោសដាក់ ពន្ធនាគារ ។
២- បុគ្គលដែលពាក់ព័ន្ធ បានគេចខ្លួនមិនដឹងជាស្ថិតនៅទីកន្លែងណា ឬស្ថិតនៅក្រៅ ដែនដីនៃព្រះរាជាណ

---

ប្រភព 3: ច្បាប់ស្តីពី ការប្រឆាំងនឹងភេរវកម្ម
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 101
៥ សប្ដាហ៍ទី ៤ ថ្ងៃ ទី ២៧ ខែ កក្កដា ឆ្នាំ ២០០៧ រាជកិច្ច ទំព័រ ៥៥៤៩
ខ.២-បុគ្គលនោះត្រូវបានសម្រេចឱ្យជាប់ទោសចំពោះបទល្មើសនោះ រួចហើយ នៅក្នុងរដ្ឋធ្វើសំណើ ។
៣-ផ្អែកតាមកថាខណ្ឌ ៤ ខាងក្រោមនេះ បុគ្គលដែលត្រូវបានចាប់ខ្លួន និងឃុំខ្លួនតាម ដីកាឬបញ្ជាឃុំខ្លួនតាមច្បាប់រហូតទល់តែរដ្ឋធ្វើសំណើ ស្នើសុំរាជរដ្ឋាភិបាលកម្ពុជាធ្វើ បត្យាប័នបុគ្គលនោះ ។
៤-ប្រសិ
លនោះ ។
៥-បុគ្គល ដែលត្រូវបានដោះលែង យោងតាមកថាខណ្ឌ ៤ ខាងលើនេះ អាចត្រូវ ចាប់ខ្លួនសារជាថ្មី ប្រសិនបើរដ្ឋធ្វើសំណើជូនសំណើសុំធ្វើបត្យាប័ន បន្ទាប់ពីបុគ្គលនោះ ត្រូវបានដោះលែង ។

---

ប្រភព 4: ច្បាប់ស្តីពីក្រមនីតិវិធីព្រហ្មទណ្ឌ នៃព្រះរាជាណាចក្រកម្ពុជា
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 581
ំឱ្យចាប់ខ្លួនបណ្តោះអាសន្ន ដែលមានគោលដៅរារាំងការគេចខ្លួនបុគ្គលដែលគេទាមទារ មិនតម្រូវឱ្យគោរពទម្រង់បែបបទដោយឡែកឡើយ ៖
បុគ្គលដែលត្រូវបានស្ថិតនៅក្រោមនីតិវិធីនៃការចាប់ខ្លួនបណ្តោះអាសន្ន ត្រូវតែបានដោះលែងឱ្យមានសេរីភាពឡើងវិញដោយឯកឯង ប្រសិនបើរាជរដ្ឋាភិបាលពុំបានទទួលឯកសារទាំងឡាយដូចដែលបានចែងនៅក្នុងមាត្រា ៥៧៩ (ការបញ្ជាក់ថាត្រឹមត្រូវចំ

---

ប្រភព 5: ក្រមនីតិវិធីព្រហ្មទណ្ឌ
មាត្រា: 202
កាលណាបុគ្គលណាម្នាក់ដែលត្រូវបានចាប់ខ្លួនដោយអនុវត្តតាមដីកាបង្គាប់ឱ្យចាប់ខ្លួន ត្រូវបានឃុំខ្លួននោះ ថិរវេលានៃការឃុំខ្លួននេះត្រូវរាប់បញ្ជូលទៅក្នុងថិរវេលានៃការឃុំខ្លួនបណ្តោះអាសន្ន ប្រសិនបើមាន ។

QUESTION: តើការផ្តល់ទីជម្រកដល់ជនដែលបានប្រព្រឹត្តបទឧក្រិដ្ឋដើម្បីគេចពីការចាប់ខ្លួនជាបទល្មើសដែរឬទេ?
Total answer pipeline: 27.46 s
Retrieval search: 0.72 s
Article selection 1: 6.53 s | prompt 7003 bytes | usage {'prompt_token_count': 2588, 'candidates_token_count': 7, 'total_token_count': 2595}
Article selection 2: 7.03 s | prompt 7021 bytes | usage {'prompt_token_count': 2573, 'candidates_token_count': 26, 'total_token_count': 2599}
LLM answer 3: 13.17 s | prompt 3402 bytes | usage {'prompt_token_count': 1083, 'candidates_token_count': 208, 'total_token_count': 1291}
Context preparation and validation: 0.01 s
ANSWER
ការផ្តល់ទីជម្រកដល់ជនដែលបានប្រព្រឹត្តបទឧក្រិដ្ឋដើម្បីគេចពីការចាប់ខ្លួន គឺជាបទល្មើស ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ឆ្នាំ ទៅ ៣ ឆ្នាំ និងពិន័យជាប្រាក់ពី ២.០០០.០០០ រៀល ទៅ ៦.០០០.០០០ រៀល។

យោង៖ មាត្រា 544 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1083, 'candidates_token_count': 208, 'total_token_count': 1291}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 544 (core-Criminal Code-544)
ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ឆ្នាំ ទៅ ៣ (បី) ឆ្នាំ និងពិន័យជា ប្រាក់ពី ២.០០០.០០០ (ពីរលាន) រៀល ទៅ ៦.០០០.០០០ (ប្រាំមួយលាន) រៀល អំពើដែលផ្តល់ឱ្យចារី សហចារី អ្នកផ្តើមគំនិត ឬអ្នកសមគំនិតក្នុងបទឧក្រិដ្ឋនូវ :
១-ទីលំនៅ ។
២-ទីកន្លែងលាក់ខ្លួន ។
៣-មធ្យោបាយសម្រាប់ការរស់នៅ ។
៤-គ្រប់មធ្យោបាយដែលអាចនាំឱ្យមានការងាយស្រួលក្នុងការគេចខ្លួន ឬក៏ឱ្យ ជននោះគេចផុតពីការស្រាវជ្រាវ ។
ប៉ុន្តែ ត្រូវបានលើកលែងឱ្យរួចផុតពីទោស :
១-បុព្វញាតិ និងបច្ឆាញាតិ បងប្អូនប
្រូវបានលើកលែងឱ្យរួចផុតពីទោស :
១-បុព្វញាតិ និងបច្ឆាញាតិ បងប្អូន

QUESTION: តាមក្រមរដ្ឋប្បវេណី តើអ្នកធានាបំណុលមានកាតព្វកិច្ចសងប្រាក់ជំនួសកូនបំណុលដែលមិនសងប្រាក់ដែរឬទេ?
Total answer pipeline: 48.19 s
Retrieval search: 0.90 s
Article selection 1: 6.22 s | prompt 6753 bytes | usage {'prompt_token_count': 2377, 'candidates_token_count': 16, 'total_token_count': 2393}
Article selection 2: 6.02 s | prompt 6690 bytes | usage {'prompt_token_count': 2394, 'candidates_token_count': 9, 'total_token_count': 2403}
Article selection 3: 5.12 s | prompt 5096 bytes | usage {'prompt_token_count': 1801, 'candidates_token_count': 13, 'total_token_count': 1814}
LLM answer 4: 29.91 s | prompt 7045 bytes | usage {'prompt_token_count': 2231, 'candidates_token_count': 497, 'total_token_count': 2728}
Context preparation and validation: 0.01 s
ANSWER
ប្រសិនបើអ្នកធានាបានធ្វើឱ្យរលត់កាតព្វកិច្ចដោយសងជំនួសកូនបំណុល អ្នកធានាត្រូវទទួលសិទ្ធិទាមទារឱ្យកូនបំណុលសងសំណងមកវិញ ប៉ុន្តែកូនបំណុលត្រូវសងត្រឹមតែកម្រិតនៃផលប្រយោជន៍ដែលខ្លួនបានទទួល។ ប្រសិនបើការធានាត្រូវបានធ្វើឡើងដោយផ្ទុយពីឆន្ទៈរបស់កូនបំណុល កូនបំណុលគ្រាន់តែត្រូវសងតាមការទាមទារសំណងត្រឹមកម្រិតនៃផលប្រយោជន៍ដែលខ្លួនបានទទួល។ កូនបំណុលអាចយកហេតុណាមួយដែលអាចតតាំងជាមួយម្ចាស់បំណុលទៅតតាំងនឹងការទាមទាររបស់អ្នកធានា ប្រសិនបើអ្នកធានាបានរួចផុតពីកាតព្វកិច្ចដោយសងជំនួសកូនបំណុលដោយពុំបានឱ្យដំណឹងទៅកូនបំណុល។

យោង៖ មាត្រា 911 និង 912 និង 913 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2231, 'candidates_token_count': 497, 'total_token_count': 2728}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 911 (core-Civil Code-911)
១-ក្នុងករណីដែលអ្នកធានាបានធានាដោយទទួលអាណត្តិពីកូនបំណុលដែលមាន កាតព្វកិច្ចចម្បង ប្រសិនបើអ្នកធានាបានធ្វើឱ្យរលត់នូវកាតព្វកិច្ច ដោយបានសង ឬ បានចេញចំណាយផេ្សងទៀតរបស់ខ្លួន ជំនួសកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង នោះអ្នកធានាត្រូវទទួលសិទ្ធិទាមទារឱ្យកូនបំណុលដែលមានកាតព្វកិច្ចចម្បងសងសំណងមកខ្លួនវិញ ។
២- អ្នកធានាដែលបានកំណត់ក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ អាចទាមទារសំណង នូវចំនួនទឹកប្រាក់ដែលខ្លួនបានចេញចំណាយ និង ចំនួនការប្រាក់លើប្រាក់ចំណាយ
- ក្រមរដ្ឋប្បវេណី, មាត្រា 912 (core-Civil Code-912)
ក្នុងករណីដែលការធានាពុំមានអាណត្តិពីកូនបំណុលដែលមានកាតព្វកិច្ចចម្បងទេ តែអ្នកធានានោះបានធ្វើឱ្យកូនបំណុលដែលមានកាតព្វកិច្ចចម្បងរួចផុតពីកាតព្វកិច្ចនោះ ដោយបានសងជំនួសកូនបំណុល ឬ ចេញចំណាយផេ្សងទៀតរបស់ខ្លួន កូនបំណុលនោះត្រូវសង តាមការទាមទារសំណង ត្រឹមតែកម្រិតនៃផលប្រយោជន៍ដែលខ្លួនបានទទួល ។ ប៉ុន្តែ ប្រសិនបើការធានានេះត្រូវបានធ្វើឡើងដោយផ្ទុយពីឆន្ទៈរបស់កូនបំណុលដែលមានកាតព្វកិច្ចចម្បង កូនបំណុលគ្រាន់តែត្រូវសងតាមការទាមទារសំណង ត្រឹម
- ក្រមរដ្ឋប្បវេណី, មាត្រា 913 (core-Civil Code-913)
១-ក្នុងករណីដែលអ្នកធានាបានរួចផុតពីកាតព្វកិច្ចដោយបានសងជំនួសកូនបំណុល ឬ ចេញចំណាយផេ្សងទៀតរបស់ខ្លួន ដោយពុំបានឱ្យដំណឹងទៅកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង អំពីការណ៍ដែលខ្លួនបានទទួលការទាមទារពីម្ចាស់បំណុលទេ ហើយប្រសិនបើកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង មានហេតុណាមួយដែលអាចតតាំងជាមួយនឹងម្ចាស់បំណុល នោះកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង អាចយកហេតុនោះទៅតតាំងនឹងការទាមទាររបស់អ្នកធានាបាន ។ ប៉ុន្តែ បើហេតុនោះជាការទូទាត់ អ្នកធានា អាចទាមទារឱ
នផ្ទាល់ទេ កូនបំណុលដែលមានកាតព្វកិច្ចចម្បងអាចចាត់ទុកថា សំណងរបស់ខ្លួន ឬ ការរួចផុតពីកាតព្វកិច្

QUESTION: តើម្ចាស់បំណុលអាចយកវត្ថុបញ្ចាំជាកម្មសិទ្ធិរបស់ខ្លួនដោយស្វ័យប្រវត្តិនៅពេលកូនបំណុលមិនសងប្រាក់ដែរឬទេ?
Total answer pipeline: 52.85 s
Retrieval search: 0.80 s
Article selection 1: 6.13 s | prompt 6880 bytes | usage {'prompt_token_count': 2412, 'candidates_token_count': 15, 'total_token_count': 2427}
Article selection 2: 6.39 s | prompt 6896 bytes | usage {'prompt_token_count': 2461, 'candidates_token_count': 11, 'total_token_count': 2472}
Article selection 3: 5.03 s | prompt 6332 bytes | usage {'prompt_token_count': 2225, 'candidates_token_count': 11, 'total_token_count': 2236}
LLM answer 4: 34.49 s | prompt 6888 bytes | usage {'prompt_token_count': 2201, 'candidates_token_count': 570, 'total_token_count': 2771}
Context preparation and validation: 0.01 s
ANSWER
ម្ចាស់បំណុលមិនអាចយកវត្ថុបញ្ចាំជាកម្មសិទ្ធិរបស់ខ្លួនដោយស្វ័យប្រវត្តិនោះទេ ប៉ុន្តែអាចទាមទារទៅតុលាការឱ្យយកវត្ថុបញ្ចាំមកសងផ្ទាល់តែម្តង លុះត្រាតែមានមូលហេតុត្រឹមត្រូវ និងត្រូវជូនដំណឹងអំពីការទាមទារនោះទៅកូនបំណុលជាមុន។ នៅពេលកូនបំណុលមិនសងបំណុល ម្ចាស់បំណុលដែលមានកិច្ចធានាអាចប្រើសិទ្ធិរបស់ខ្លួនបានដោយផ្ទាល់ចំពោះគណនី matrix ប្រសិនបើកូនបំណុលមិនសងបំណុលក្នុងគណនី ឬសិទ្ធិទទួលការបង់ប្រាក់ផ្សេងទៀត។ នៅពេលកូនបំណុលមិនសងបំណុល ម្ចាស់បំណុលមានកិច្ចធានាមានសិទ្ធិកាន់កាប់ ឬគ្រប់គ្រងទ្រព្យធានាដោយមិនចាំបាច់ប្ដឹងទៅតុលាការ បើកូនបំណុលបានយល់ព្រមប្រគល់ឱ្យដោយស្ម័គ្រចិត្តបន្ទាប់ពីកូនបំណុលមិនបានសងបំណុល matrix។

យោង៖ មាត្រា 832 នៃក្រមរដ្ឋប្បវេណី។ មាត្រា 47 និង 48 នៃច្បាប់ស្តីពីប្រតិបត្តិការដែលមានកិច្ចធានា។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2201, 'candidates_token_count': 570, 'total_token_count': 2771}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 832 (core-Civil Code-832)
១-ប្រសិនបើម្ចាស់សិទ្ធិលើការបញ្ចាំចលនវត្ថុមិនបានទទួលការសងចំពោះសិទ្ធិលើបំណុលរបស់ខ្លួនទេ ម្ចាស់សិទ្ធិនោះអាចទាមទារទៅតុលាការឱ្យយកវត្ថុបញ្ចាំមកសងផ្ទាល់តែម្តង តាមការវាយតម្លៃរបស់អ្នកវាយតម្លៃបាន លុះត្រាតែមានមូលហេតុត្រឹមត្រូវ ។ ក្នុងករណីនេះ ម្ចាស់សិទ្ធិលើការបញ្ចាំត្រូវជូនដំណឹងអំពីការទាមទារនោះទៅកូនបំណុលជាមុន ។
២-ក្នុងករណីដែលបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ បើចំនួនទឹកប្រាក់ដែលវាយតម្លៃដោយអ្នកវាយតម្លៃនោះ លើសពីចំនួននៃ
- ច្បាប់ស្តីពីប្រតិបត្តិការដែលមានកិច្ចធានា, មាត្រា 47 (4050-article-47)
១- នៅពេលកូនបំណុលមិនសងបំណុលក្នុងគណនី ឬ សិទ្ធិទទួលការបង់ប្រាក់ផ្សេងទៀត ម្ចាស់បំណុលដែលមានកិច្ចធានា អាចប្រើសិទ្ធិរបស់ខ្លួនបានដោយផ្ទាល់ចំពោះគណនី matrix
២- នៅពេលកូនបំណុលមិនសងបំណុលក្នុងករណី កិច្ចសន្យាដែលមានកិច្ចធានា ឬសិទ្ធិទទួលការបង់ប្រាក់ផ្សេងទៀត ឬ នៅពេលដែលកូនបំណុលបានសងភាគ ម្ចាស់បំណុលដែលមានកិច្ចធានា មានសិទ្ធិជូនដំណឹងអំពីសិទ្ធិរបស់ខ្លួន ទៅកូនបំណុលនៃគណនី ឬ ភាគីកិច្ចសន្យា ដើម្បីឱ្យបង់ប្រាក់ថ្វាយម្ចាស់បំណុលដែលមានកិច្ចធានា និ
- ច្បាប់ស្តីពីប្រតិបត្តិការដែលមានកិច្ចធានា, មាត្រា 48 (4050-article-48)
១- នៅពេលកូនបំណុលមិនសងបំណុល ម្ចាស់បំណុលមានកិច្ចធានាមានសិទ្ធិកាន់កាប់ ឬគ្រប់គ្រងទ្រព្យធានាដោយមិនចាំបាច់ប្ដឹងទៅតុលាការ បើកូនបំណុលបានយល់ព្រមប្រគល់ឱ្យដោយស្ម័គ្រចិត្តបន្ទាប់ពីកូនបំណុលមិនបានសងបំណុល matrix
២- នៅពេលកូនបំណុលមិនសងបំណុល ម្ចាស់បំណុលមានកិច្ចធានាមានសិទ្ធិស្នើសុំសេចក្តីសម្រេចពីកិច្ចការប្រញាប់ ឬ ការបញ្ជាការពារលើកទីតុលាការដែលអនុញ្ញាតឱ្យម្ចាស់បំណុលមានកិច្ចធានាកាន់កាប់ ឬ គ្រប់គ្រងទ្រព្យធានា matrix
ក- សារជុំវិញត្រូវផ្ដោត
ិច្ចធានាកាន់កាប់ ឬ គ្រប់គ្រងទ្រព្យធានា matrix
ក- សារជុំវិញត្រូវផ្ដោតតែលើបញ្ហាដែ

QUESTION: តើម្ចាស់បំណុលមានកាតព្វកិច្ចថែរក្សាវត្ថុបញ្ចាំយ៉ាងដូចម្តេច?
Total answer pipeline: 44.71 s
Retrieval search: 0.79 s
Article selection 1: 6.13 s | prompt 6873 bytes | usage {'prompt_token_count': 2501, 'candidates_token_count': 13, 'total_token_count': 2514}
Article selection 2: 6.65 s | prompt 6900 bytes | usage {'prompt_token_count': 2454, 'candidates_token_count': 15, 'total_token_count': 2469}
Article selection 3: 6.33 s | prompt 6629 bytes | usage {'prompt_token_count': 2366, 'candidates_token_count': 15, 'total_token_count': 2381}
LLM answer 4: 24.80 s | prompt 6812 bytes | usage {'prompt_token_count': 2228, 'candidates_token_count': 395, 'total_token_count': 2623}
Context preparation and validation: 0.01 s
ANSWER
ម្ចាស់បំណុលមានកាតព្វកិច្ចថែរក្សាទ្រព្យដាក់បញ្ចាំឱ្យដូចជាទ្រព្យរបស់ខ្លួន ហើយបើទ្រព្យនោះខូចខាតដោយអំពើកំហុសរបស់ខ្លួន ខ្លួនត្រូវសងតម្លៃខូចខាតនោះដោយកាត់ប្រាក់ក្នុងបំណុលបាន។ ម្ចាស់សិទ្ធិលើការបញ្ចាំត្រូវកាន់កាប់វត្ថុបញ្ចាំនោះដោយប្រុងប្រយ័ត្នក្នុងនាមជាអ្នកគ្រប់គ្រងដោយសុចរិត។ ម្ចាស់បំណុលដែលមានកិច្ចធានាត្រូវយកចិត្តទុកដាក់ក្នុងការថែរក្សា និងថែទាំទ្រព្យធានាដែលខ្លួនកាន់កាប់ឱ្យបានគង់វង្ស។

យោង៖ មាត្រា 212 នៃច្បាប់ស្តីពីភូមិបាល។ មាត្រា 823 នៃក្រមរដ្ឋប្បវេណី។ មាត្រា 8 នៃច្បាប់ស្តីពីប្រតិបត្តិការដែលមានកិច្ចធានា។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2228, 'candidates_token_count': 395, 'total_token_count': 2623}
SELECTED SOURCES

- ច្បាប់ស្តីពីភូមិបាល, មាត្រា 212 (1081-article-212)
ម្ចាស់បំណុលដែលបានកាន់កាប់ទ្រព្យដាក់បញ្ចាំអាចមានសិទ្ធិអាស្រ័យផលលើទ្រព្យនោះដូចជាអ្នកផលភោគដែរ លុះត្រាតែមានចែងនៅក្នុងកិច្ចសន្យាដាក់បញ្ចាំ ៖ ម្ចាស់បំណុលមានកាតព្វកិច្ចថែរក្សាទ្រព្យនោះឱ្យដូចជាទ្រព្យរបស់ខ្លួន ៖ បើទ្រព្យនោះខូចខាតដោយអំពើកំហុសណាមួយរបស់ខ្លួន ខ្លួនត្រូវសងតម្លៃខូចខាតនោះដោយកាត់ប្រាក់ក្នុងបំណុលបាន ៖
- ក្រមរដ្ឋប្បវេណី, មាត្រា 823 (core-Civil Code-823)
១-ម្ចាស់សិទ្ធិលើការបញ្ចាំ ត្រូវកាន់កាប់វត្ថុបញ្ចាំនោះដោយប្រុងប្រយ័ត្នក្នុងនាម ជាអ្នកគ្រប់គ្រងដោយសុចរិត ។
២-ប្រសិនបើម្ចាស់សិទ្ធិលើការបញ្ចាំបានធ្វើផ្ទុយនឹងបញ្ញត្តិនៃកថាខណ្ឌទី ១ ខាងលើនេះ កូនបំណុលអាចទាមទាររំលត់សិទ្ធិលើការបញ្ចាំនោះបាន ។
- ច្បាប់ស្តីពីប្រតិបត្តិការដែលមានកិច្ចធានា, មាត្រា 8 (4050-article-8)
១-ម្ចាស់បំណុលដែលមានកិច្ចធានា ត្រូវយកចិត្តទុកដាក់ក្នុងការថែរក្សា និងថែរក្សាទ្រព្យធានាដែលខ្លួនកាន់កាប់ឱ្យបានគង់វង្ស ៖
២-លើកលែងតែមានការព្រមព្រៀងផ្សេងអំពីនេះ បើទ្រព្យធានាស្ថិតក្នុងការកាន់កាប់របស់ម្ចាស់បំណុល ៖
ក-ចំណាយសមស្របប្រមូលចេញដោយម្ចាស់បំណុល និងធានាដោយទ្រព្យធានារាប់បញ្ចូលទាំងថ្លៃថែទាំទ្រព្យធានារ៉ាប់ រងពន្ធនិ

QUESTION: តើម្ចាស់បំណុលអាចប្រើប្រាស់វត្ថុបញ្ចាំដោយគ្មានការយល់ព្រមពីអ្នកដាក់បញ្ចាំដែរឬទេ?
Total answer pipeline: 27.30 s
Retrieval search: 0.75 s
Article selection 1: 6.19 s | prompt 7100 bytes | usage {'prompt_token_count': 2516, 'candidates_token_count': 15, 'total_token_count': 2531}
Article selection 2: 6.91 s | prompt 6680 bytes | usage {'prompt_token_count': 2423, 'candidates_token_count': 26, 'total_token_count': 2449}
LLM answer 3: 13.44 s | prompt 7012 bytes | usage {'prompt_token_count': 2314, 'candidates_token_count': 157, 'total_token_count': 2471}
Context preparation and validation: 0.01 s
ANSWER
ម្ចាស់បំណុលមិនអាចប្រើប្រាស់វត្ថុបញ្ចាំដោយគ្មានការយល់ព្រមពីអ្នកដាក់បញ្ចាំបានទេ លុះត្រាតែមានការយល់ព្រម ឬត្រឹមតែកម្រិតដែលចាំបាច់ក្នុងការរក្សាវត្ថុបញ្ចាំនោះ។

យោង៖ មាត្រា 831 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2314, 'candidates_token_count': 157, 'total_token_count': 2471}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 831 (core-Civil Code-831)
១- បើពុំមានការយល់ព្រមពីសំណាក់កូនបំណុលទេ ម្ចាស់សិទ្ធិលើការបញ្ចាំ មិនអាចប្រើប្រាស់ ឬ ជួលវត្ថុបញ្ចាំបានឡើយ ។ ប៉ុន្តែ ម្ចាស់សិទ្ធិលើការបញ្ចាំអាចប្រើប្រាស់បាន ត្រឹមតែកម្រិតដែលចាំបាច់ក្នុងការរក្សាវតុ្ថបញ្ចាំនោះ ។
២- បើម្ចាស់សិទ្ធិលើការបញ្ចាំបានប្រព្រឹត្តផ្ទុយនឹងបញ្ញត្តិនៃកថាខណ្ឌទី ១ ខាងលើនេះ កូនបំណុលអាចទាមទារឱ្យរំលត់សិទ្ធិលើការប

QUESTION: តើម្ចាស់សត្វឆ្កែត្រូវទទួលខុសត្រូវសងសំណងនៅពេលសត្វឆ្កែរបស់ខ្លួនខាំអ្នកដទៃឱ្យរងរបួសដែរឬទេ?
Total answer pipeline: 23.28 s
Retrieval search: 0.88 s
Article selection 1: 6.53 s | prompt 6963 bytes | usage {'prompt_token_count': 2587, 'candidates_token_count': 11, 'total_token_count': 2598}
Article selection 2: 5.98 s | prompt 6757 bytes | usage {'prompt_token_count': 2451, 'candidates_token_count': 9, 'total_token_count': 2460}
LLM answer 3: 9.88 s | prompt 6572 bytes | usage {'prompt_token_count': 2153, 'candidates_token_count': 104, 'total_token_count': 2257}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលដែលកាន់កាប់សត្វត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាតដែលកើតឡើងដល់អ្នកដទៃ ដោយសត្វដែលខ្លួនកាន់កាប់។

យោង៖ មាត្រា 750 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2153, 'candidates_token_count': 104, 'total_token_count': 2257}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 750 (core-Civil Code-750)
បុគ្គលដែលកាន់កាប់សត្វ ត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាតដែលកើតឡើង ដល់អ្នកដទៃ ដោយសត្វដែលខ្លួនកាន់កាប់ ។

QUESTION: តើក្រុមហ៊ុនត្រូវទទួលខុសត្រូវសងសំណងចំពោះការខូចខាតដែលបុគ្គលិកបង្កឡើងក្នុងពេលបំពេញការងារដែរឬទេ?
Total answer pipeline: 42.97 s
Retrieval search: 0.82 s
Article selection 1: 6.09 s | prompt 6748 bytes | usage {'prompt_token_count': 2353, 'candidates_token_count': 11, 'total_token_count': 2364}
Article selection 2: 6.55 s | prompt 7105 bytes | usage {'prompt_token_count': 2498, 'candidates_token_count': 15, 'total_token_count': 2513}
Article selection 3: 5.30 s | prompt 6098 bytes | usage {'prompt_token_count': 2145, 'candidates_token_count': 11, 'total_token_count': 2156}
LLM answer 4: 24.19 s | prompt 6240 bytes | usage {'prompt_token_count': 2017, 'candidates_token_count': 372, 'total_token_count': 2389}
Context preparation and validation: 0.01 s
ANSWER
ក្រុមហ៊ុនត្រូវទទួលខុសត្រូវសងសំណងចំពោះការខូចខាតដែលបុគ្គលិកបង្កឡើងក្នុងពេលបំពេញការងារ ប្រសិនបើការខូចខាតនោះបង្កឡើងដោយខុសច្បាប់ ដោយកំហុសចេតនា ឬ ដោយកំហុសអចេតនា ក្នុងការអនុវត្តកិច្ចការ ។ ក្រុមហ៊ុនអាចចេញសងការចំណាយ ឬ ការខូចខាតសមហេតុសមផលដែលទទួលរងដោយអភិបាល អ្នកគ្រប់គ្រង ឬ បុគ្គលិកនៅពេលបម្រើការងារឱ្យក្រុមហ៊ុន ប្រសិនបើការបំពេញភារកិច្ចនោះអនុវត្តដោយស្មោះត្រង់ និងសមហេតុសមផល ។

យោង៖ មាត្រា 747 នៃក្រមរដ្ឋប្បវេណី។ មាត្រា 133 នៃច្បាប់ស្តីពី សហគ្រាសពាណិជ្ជកម្ម ២០០៥។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2017, 'candidates_token_count': 372, 'total_token_count': 2389}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 747 (core-Civil Code-747)
១- បុគ្គលដែលប្រើនិយោជិតដើម្បីអនុវត្តកិច្ចការ ត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាត ដែលនិយោជិតបានបង្កដល់អ្នកដទៃដោយខុសច្បាប់ ដោយកំហុសចេតនា ឬ ដោយកំហុសអចេតនា នៅក្នុងការអនុវត្តកិច្ចការនោះ ។
២- បុគ្គលដែលស្ថិតក្នុងឋានៈត្រូវត្រួតពិនិត្យនិយោជិតជំនួសនិយោជក ត្រូវទទួលខុសត្រូវដូចគ្នានឹងនិយោជកដែរ ។ ប៉ុន្តែ បញ្ញត្តិនេះមិនត្រូវយកមកអនុវត្តឡើយ ចំពោះករណីដែលបុគ្គលនោះបានត្រួតពិនិត្យដោយត្រឹមត្រូវ ។
៣- និយោជក ឬ អ្នកត្រួតពិនិត្យជំនួស អាច
្រួតពិនិត្យដោយត្រឹមត្រូវ ។
៣- និយោជក ឬ អ្នកត្រួតពិនិត្យជំនួស អាចទាមទារសំណងពីនិយោជិត
- ច្បាប់ស្តីពី សហគ្រាសពាណិជ្ជកម្ម ២០០៥, មាត្រា 133 (956-article-133)
ែលបង្ហាញដោយអ្នកគ្រប់គ្រងណាម្នាក់របស់ក្រុមហ៊ុននោះ ឬ ជនណាម្នាក់ផ្សេងអំពីបុគ្គលទាំងនោះ ៕
ការចេញសងត្រូវ បានអនុវត្តចំពោះតែការចំណាយ ឬ ការខូចខាតសមហេតុសមផលដែលទទួលរងដោយអភិបាល អ្នកគ្រប់គ្រង ឬ បុគ្គលិកនៅពេលបម្រើការងារឱ្យក្រុមហ៊ុនប៉ុណ្ណោះ ៕
ក្រុមហ៊ុនអាចចេញសងការចំណាយរបស់អភិបាលបច្ចុប្បន្ន ឬអភិបាលពីមុន អ្នកគ្រប់គ្រង ឬ បុគ្គលិករបស់ក្រុមហ៊ុនក្នុងការបំពេញភារកិច្ចដែលបានអនុវត្តដោយស្មោះត្រង់ និងសមហេតុសមផល ៕
ការចេញសងត្រូវធ្វើឡើងនៅពេលដែលអភិបាល អ្នកគ្រប់គ្រង ឬ បុគ្គលិកបានសំអាងក្នុងឆន្ទៈល្អនៅលើកំណត់ហេតុ ឬ របាយការណ៍ ដែលម

QUESTION: តើម្ចាស់ចំណតម៉ូតូដែលគិតថ្លៃសេវាត្រូវទទួលខុសត្រូវចំពោះការបាត់បង់ម៉ូតូរបស់អតិថិជនដែរឬទេ?
Total answer pipeline: 38.99 s
Retrieval search: 0.57 s
Article selection 1: 6.03 s | prompt 6961 bytes | usage {'prompt_token_count': 2505, 'candidates_token_count': 11, 'total_token_count': 2516}
Article selection 2: 5.92 s | prompt 6665 bytes | usage {'prompt_token_count': 2354, 'candidates_token_count': 15, 'total_token_count': 2369}
Article selection 3: 5.72 s | prompt 6308 bytes | usage {'prompt_token_count': 2229, 'candidates_token_count': 9, 'total_token_count': 2238}
LLM answer 4: 20.74 s | prompt 5311 bytes | usage {'prompt_token_count': 1700, 'candidates_token_count': 353, 'total_token_count': 2053}
Context preparation and validation: 0.02 s
ANSWER
ម្ចាស់ចំណតម៉ូតូដែលគិតថ្លៃសេវាត្រូវទទួលខុសត្រូវចំពោះការបាត់បង់ម៉ូតូរបស់អតិថិជន ប្រសិនបើម៉ូតូនោះបាត់បង់ ឬខូចខាត លើកលែងតែម្ចាស់ចំណតមានភស្តុតាងបញ្ជាក់ថា ខ្លួនមានការប្រុងប្រយ័ត្ននៅក្នុងការរក្សាម៉ូតូនោះ។ ក្នុងករណីដែលម៉ូតូបាត់បង់ ឬខូចខាត អ្នកទទួលបញ្ញើត្រូវសងសំណងនៃការខូចខាត លើកលែងតែអ្នកទទួលបញ្ញើបានបញ្ជាក់អំពីការគ្មានកំហុស ចំពោះការធ្វើឱ្យបាត់បង់ ឬខូចខាតនោះ។

យោង៖ មាត្រា 103 នៃក្រឹត្យ-ច្បាប់ស្តីពី កិច្ចសន្យា និងការទទួលខុសត្រូវក្រៅកិច្ចសន្យា។ មាត្រា 674 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1700, 'candidates_token_count': 353, 'total_token_count': 2053}
SELECTED SOURCES

- ក្រឹត្យ-ច្បាប់ស្តីពី កិច្ចសន្យា និងការទទួលខុសត្រូវក្រៅកិច្ចសន្យា, មាត្រា 103 (1451-article-38)
បើធ្វើឱ្យបាត់បង់ ហើយបញ្ញើនោះត្រូវអន្តរាយដោយចោរកម្ម អ្នកទទួលបញ្ញើមិនបាច់ត្រូវសងទេ ប្រសិនបើ អ្នកទទួលបញ្ញើមានភស្តុតាងបញ្ជាក់ថា ខ្លួនមានការប្រុងប្រយ័ត្ននៅក្នុងការរក្សាបញ្ញើនោះ ៖
ប៉ុន្តែម្ចាស់សណ្ឋាគារ ម្ចាស់ផ្ទះជួល ម្ចាស់ភោជនីយដ្ឋាន ត្រូវទទួលខុសត្រូវលើទ្រព្យសម្បត្តិរបស់អ្នក ទាំងឡាយ ដែលមក ស្នាក់អាស្រ័យនៅក្នុងគ្រឹះស្ថានរបស់ខ្លួន បានធ្វើឱ្យទោរនៅក្នុងគ្រឹះស្ថានរបស់ខ្លួន ហើយអន្តរាយដោយចោរកម្ម ៖
- ក្រមរដ្ឋប្បវេណី, មាត្រា 674 (core-Civil Code-674)
១- នៅក្នុងករណីដែលបានធ្វើឱ្យបាត់បង់ ឬ បានធ្វើឱ្យបែកបាក់វត្ថុបញ្ញើនោះ អ្នកទទួលបញ្ញើ ត្រូវសងសំណងនៃការខូចខាតនោះ ។ ប៉ុន្តែ បញ្ញត្តិនេះមិនត្រូវយកមកអនុវត្តឡើយ បើអ្នកទទួលបញ្ញើបានបញ្ជាក់អំពីការគ្មានកំហុស ចំពោះការធ្វើឱ្យបាត់បង់ ឬ បែកបាក់នោះ ។
២- ក្នុងករណីដែលបញ្ញើត្រូវបានធ្វើឡើង តាមការទាមទាររបស់អ្នកទទួលបញ្ញើ ប្រសិនបើគ្មានការបញ្ជាក់ថាជាករណីប្រធានសក្តិទេ អ្នកទទួលបញ្ញើមិនអាចរួចផុតពីការទទួលខុសត្រូវ ចំពោះការធ្វើឱ្យបាត់បង់ ឬ បែក
្ញើមិនអាចរួចផុតពីការទទួលខុសត្រូវ ចំពោះការធ្វើឱ្យបាត់បង់ ឬ បែកបាក់បានឡើយ ។
៣- នៅទីកន្

QUESTION: តើម្ចាស់ដីមានសិទ្ធិកាត់មែកឈើរបស់អ្នកជិតខាងដែលលយចូលក្នុងដីរបស់ខ្លួនដែរឬទេ?
Total answer pipeline: 21.05 s
Retrieval search: 0.61 s
Article selection 1: 6.48 s | prompt 6804 bytes | usage {'prompt_token_count': 2495, 'candidates_token_count': 11, 'total_token_count': 2506}
Article selection 2: 6.72 s | prompt 6566 bytes | usage {'prompt_token_count': 2326, 'candidates_token_count': 26, 'total_token_count': 2352}
LLM answer 3: 7.23 s | prompt 4456 bytes | usage {'prompt_token_count': 1435, 'candidates_token_count': 71, 'total_token_count': 1506}
Context preparation and validation: 0.00 s
ANSWER
ម្ចាស់ដីមានសិទ្ធិកាត់មែកឈើអ្នកជិតខាងដែលលយចូលក្នុងដីរបស់ខ្លួន។

យោង៖ មាត្រា 142 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1435, 'candidates_token_count': 71, 'total_token_count': 1506}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 142 (core-Civil Code-142)
នៅពេលដែលមែកឈើ ឬ ឫសឈើនៃដីជិតខាង បានលយចូលមកដីរបស់ខ្លួន កម្មសិទ្ធិករនៃដីអាចយកផលពី មែកឈើ ឬ ឫសឈើនោះ ឬ កាប់មែកឈើ ឬ ឫសឈើ នោះបាន ។

QUESTION: តើអ្នកដែលរើសបានកាបូបរបស់អ្នកដទៃមានកាតព្វកិច្ចប្រគល់វត្ថុដែលរើសបានទៅឱ្យអ្នកណា?
Total answer pipeline: 14.18 s
Retrieval search: 1.18 s
Article selection 1: 6.67 s | prompt 7090 bytes | usage {'prompt_token_count': 2556, 'candidates_token_count': 17, 'total_token_count': 2573}
Article selection 2: 6.31 s | prompt 6935 bytes | usage {'prompt_token_count': 2528, 'candidates_token_count': 17, 'total_token_count': 2545}
Context preparation and validation: 0.01 s
ANSWER
🔎 ខ្ញុំមិនអាចរកឃើញព័ត៌មានច្បាប់ដែលពាក់ព័ន្ធគ្រប់គ្រាន់សម្រាប់សំណួរនេះទេ។

សូមសរសេរសំណួរឡើងវិញជាភាសាខ្មែរ ឬបន្ថែមព័ត៌មានលម្អិត ដូចជា៖

- ឈ្មោះច្បាប់
- លេខមាត្រា
- ប្រធានបទច្បាប់
SUFFICIENT EVIDENCE
False
MODEL USAGE
{}
RAW MODEL RESPONSES
ARTICLE SELECTION
{"source_ids":[1,2,3,4,5,6]}
ARTICLE SELECTION
{"source_ids":[1,2,3,4,6,9]}

QUESTION: តើអ្នកជិតខាងដែលរងផលប៉ះពាល់ពីសំឡេងរំខានមានសិទ្ធិទាមទារឱ្យបញ្ឈប់សំឡេងនោះដែរឬទេ?
Total answer pipeline: 78.00 s
Retrieval search: 0.62 s
Article selection 1: 6.53 s | prompt 6897 bytes | usage {'prompt_token_count': 2470, 'candidates_token_count': 11, 'total_token_count': 2481}
Article selection 2: 6.51 s | prompt 6956 bytes | usage {'prompt_token_count': 2517, 'candidates_token_count': 8, 'total_token_count': 2525}
LLM answer 3: 64.33 s | prompt 6249 bytes | usage {'prompt_token_count': 2065, 'candidates_token_count': 1166, 'total_token_count': 3231}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលមិនត្រូវធ្វើសកម្មភាពបញ្ចេញសំឡេង រំញ័រ ឬពន្លឺ ដែលបង្កឱ្យមានការរំខានដល់ការរស់នៅ ឬមានផលប៉ះពាល់ដល់សុខភាព ផលប្រយោជន៍សាធារណៈឬឯកជន។ ក្រសួងស្ថាប័នមានសមត្ថកិច្ចពាក់ព័ន្ធនិងរដ្ឋបាលថ្នាក់ក្រោមជាតិត្រូវដាក់បញ្ចូលលក្ខខណ្ឌតម្រូវនៅក្នុងលិខិតអនុញ្ញាតនៃគម្រោងសាងសង់ ឬគម្រោងដែលអាចបង្កឱ្យមានផលប៉ះពាល់ដោយសារការបញ្ចេញសំឡេង ឬរំញ័រ ដើម្បីធានាបានការការពារនិងកាត់បន្ថយការបញ្ចេញសំឡេងនិងរំញ័រ។ ក្នុងករណីដែលអំពើរំខានដល់ជីវភាពរស់នៅដែលមកពីឧស្ម័ន ចំហាយទឹក ក្លិន ផ្សែង ម្រែងភ្លើង កំដៅ សមេ្លង រំញ័រ ជាអាទិ៍ ដែលកើតពីដីរបស់អ្នកដទៃ ស្ថិតនៅក្នុងទំហំនៃការប្រើប្រាស់ជាធម្មតា ហើយបទដ្ឋានគតិយុត្តមិនបានហាមឃាត់ទេ កម្មសិទ្ធិករនៃដីមិនអាចទាមទារឱ្យអ្នកដទៃបពា្ឈប់នូវអំពើដែលធ្វើឱ្យមានឥទ្ធិពលដល់ដីខ្លួនបានឡើយ។ ក្នុងករណីដែលបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ កម្មសិទ្ធិករនៃដី ដែលទទួលឥទ្ធិពលអាក្រក់ដ៏ធ្ងន់ធ្ងរ តាមភាពជាក់ស្តែង អាចទាមទារឱ្យអ្នកដែលរំខានដល់ជីវភាពរស់នៅនោះសងសំណងសមរម្យបាន។ ក្រមរដ្ឋប្បវេណី មាត្រា 152 កំណត់ថា កម្មសិទ្ធិករដែលមានបំណងធ្វើនៅលើដីរបស់ខ្លួន នូវអំពើដែលនឹងអាចរំខានដល់ជីវភាពរស់នៅរបស់អ្នកជិតខាង ដោយការខួងអណ្តូង ការជីកស្ទង់ ការជីករុករក ឬ ដោយការទុកវត្ថុមានគ្រោះថ្នាក់ វត្ថុដែលរំខានដល់អ្នកដទៃ ឬ វត្ថុគ្មានអនាម័យ ត្រូវអនុលោមតាមបញ្ញតិ្តពិសេសដែលកំណត់អំពីចម្ងាយដែលត្រូវគោរព និង អំពើដែលត្រូវអនុវត្ត។

យោង៖ មាត្រា 161 និង 33 នៃព្រះរាជក្រម នស/រកម/០៦២៣/០០៧ អនុម័យនៅថ្ងៃទី១៣ ខែមិថុនា ឆ្នាំ២០២៣ ស្តីពីក្រមបរិស្ថាននិងធនធានធម្មជាតិ។ មាត្រា 140 និង 152 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2065, 'candidates_token_count': 1166, 'total_token_count': 3231}
SELECTED SOURCES

- ព្រះរាជក្រម នស/រកម/០៦២៣/០០៧ អនុម័យនៅថ្ងៃទី១៣ ខែមិថុនា ឆ្នាំ២០២៣ ស្តីពីក្រមបរិស្ថាននិងធនធានធម្មជាតិ, មាត្រា 161 (13453-article-161)
បុគ្គលមិនត្រូវធ្វើសកម្មភាពបញ្ចេញសំឡេង រំញ័រ ឬពន្លឺ ដែលបង្កឱ្យមានការរំខានដល់ការរស់នៅក្នុងឬ
មានផលប៉ះពាល់ដល់សុខភាព ផលប្រយោជន៍សាធារណៈឬឯកជន។
- ព្រះរាជក្រម នស/រកម/០៦២៣/០០៧ អនុម័យនៅថ្ងៃទី១៣ ខែមិថុនា ឆ្នាំ២០២៣ ស្តីពីក្រមបរិស្ថាននិងធនធានធម្មជាតិ, មាត្រា 33 (13453-article-333)
ក្រសួងស្ថាប័នមានសមត្ថកិច្ចពាក់ព័ន្ធនិងរដ្ឋបាលថ្នាក់ក្រោមជាតិត្រូវដាក់បញ្ចូលលក្ខខណ្ឌតម្រូវនៅក្នុងលិខិតអនុញ្ញាតនៃគម្រោងសាងសង់ ឬគម្រោងដែលអាចបង្កឱ្យមានផលប៉ះពាល់ដោយសារការបញ្ចេញសំឡេង ឬរំញ័រ ដើម្បីធានាបានការការពារនិងកាត់បន្ថយការបញ្ចេញសំឡេងនិងរំញ័រ។
- ក្រមរដ្ឋប្បវេណី, មាត្រា 140 (core-Civil Code-140)
១- ក្នុងករណីដែលអំពើរំខានដល់ជីវភាពរស់នៅដែលមកពីឧស្ម័ន ចំហាយទឹក ក្លិន ផ្សែង ម្រែងភ្លើង កំដៅ សមេ្លង រំញ័រ ជាអាទិ៍ ដែលកើតពីដីរបស់អ្នកដទៃ ស្ថិតនៅក្នុងទំហំនៃការប្រើប្រាស់ជាធម្មតា ហើយបទដ្ឋានគតិយុត្តមិនបានហាមឃាត់ទេ កម្មសិទ្ធិករនៃដីមិនអាចទាមទារឱ្យអ្នកដទៃបពា្ឈប់នូវអំពើដែលធ្វើឱ្យមានឥទ្ធិពលដល់ដីខ្លួនបានឡើយ ។
២- ក្នុងករណីដែលបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ កម្មសិទ្ធិករនៃដី ដែលទទួលឥទ្ធិពលអាក្រក់ដ៏ធ្ងន់ធ្ងរ តាមភ
ងលើនេះ កម្មសិទ្ធិករនៃដី ដែលទទួលឥទ្ធិពលអាក្រក់ដ៏ធ្ងន់ធ្ងរ តាមភាពជាក់ស្តែង អាចទាមទារឱ្យអ្នកដែលរំខាន
- ក្រមរដ្ឋប្បវេណី, មាត្រា 152 (core-Civil Code-152)
កម្មសិទ្ធិករដែលមានបំណងធ្វើនៅលើដីរបស់ខ្លួន នូវអំពើដែលនឹងអាចរំខានដល់ជីវភាពរស់នៅរបស់អ្នកជិតខាង ដោយការខួងអណ្តូង ការជីកស្ទង់ ការជីករុករក ឬ ដោយការទុកវត្ថុមានគ្រោះថ្នាក់ វត្ថុដែលរំខានដល់អ្នកដទៃ ឬ វត្ថុគ្មានអនាម័យ ត្រូវអនុលោមតាមបញ្ញតិ្តពិសេសដែលកំណត់អំពីចម្ងាយដែលត្រូវគោរព និង អំពើដែលត្រូវអនុវត្ត ។

QUESTION: តើសន្តតិជនអាចបោះបង់សន្តតិកម្មក្នុងរយៈពេលប៉ុន្មានខែ?
Total answer pipeline: 23.80 s
Retrieval search: 0.76 s
Article selection 1: 5.47 s | prompt 6548 bytes | usage {'prompt_token_count': 2343, 'candidates_token_count': 10, 'total_token_count': 2353}
Article selection 2: 5.90 s | prompt 6540 bytes | usage {'prompt_token_count': 2385, 'candidates_token_count': 11, 'total_token_count': 2396}
LLM answer 3: 11.67 s | prompt 6924 bytes | usage {'prompt_token_count': 2252, 'candidates_token_count': 129, 'total_token_count': 2381}
Context preparation and validation: 0.01 s
ANSWER
សន្តតិជនអាចធ្វើការយល់ព្រម ឬ បោះបង់សន្តតិកម្មក្នុងរយៈពេល ៣ (បី) ខែ គិតចាប់ពីពេលដែលបានដឹងថា សន្តតិកម្មចំពោះខ្លួន បានចាប់ផ្តើម។

យោង៖ មាត្រា 1248 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2252, 'candidates_token_count': 129, 'total_token_count': 2381}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 1248 (core-Civil Code-1248)
១- សន្តតិជន ត្រូវធ្វើការយល់ព្រម ឬ ការបោះបង់សន្តតិកម្ម ទាំងស្រុង ឬ ដោយកម្រិត នៅក្នុងអំឡុងពេល ៣ (បី) ខែ គិតចាប់ពីពេលដែលបានដឹងថា សន្តតិកម្មចំពោះខ្លួន បានចាប់ផ្តើម ។ ប៉ុន្តែ អំឡុងពេលនេះ អាចពន្យារទៀតបាន តាមពាក្យសុំរបស់សន្តតិជនទៅតុលាការ ។
២- សន្តតិជន អាចធ្វើការស្រាវជ្រាវមត៌កបាន នៅមុនពេលធ្វើការយល់ព្រម ឬ ការបោះបង់ ។

QUESTION: តាមក្រមរដ្ឋប្បវេណី តើបុគ្គលដែលមានចំណងអាពាហ៍ពិពាហ៍ស្របច្បាប់អាចរៀបអាពាហ៍ពិពាហ៍ថ្មីបានដែរឬទេ?
Total answer pipeline: 37.54 s
Retrieval search: 0.62 s
Article selection 1: 6.19 s | prompt 6885 bytes | usage {'prompt_token_count': 2519, 'candidates_token_count': 11, 'total_token_count': 2530}
Article selection 2: 5.75 s | prompt 6600 bytes | usage {'prompt_token_count': 2366, 'candidates_token_count': 15, 'total_token_count': 2381}
Article selection 3: 5.57 s | prompt 5613 bytes | usage {'prompt_token_count': 2035, 'candidates_token_count': 15, 'total_token_count': 2050}
LLM answer 4: 19.39 s | prompt 6706 bytes | usage {'prompt_token_count': 2235, 'candidates_token_count': 282, 'total_token_count': 2517}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលដែលមានចំណងអាពាហ៍ពិពាហ៍ស្របច្បាប់ មិនអាចរៀបអាពាហ៍ពិពាហ៍ថ្មីបានទេ ប្រសិនបើចំណងមុនមិនទាន់រលាយ ឬនៅក្នុងរយៈពេលហាមឃាត់តាមមាត្រា ៩៥០ ។ ការរៀបអាពាហ៍ពិពាហ៍ថ្មីខុសពីច្បាប់ ត្រូវចាត់ទុកជាបទទ្វេពន្ធភាព ប្រសិនបើចំណងមុនមិនទាន់រលាយ ឬនៅក្នុងរយៈពេលហាមឃាត់តាមមាត្រា ៩៥០ ។

យោង៖ មាត្រា 950 នៃក្រមរដ្ឋប្បវេណី។ មាត្រា 4 នៃច្បាប់ស្តីពីឯកពន្ធភាព។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2235, 'candidates_token_count': 282, 'total_token_count': 2517}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 950 (core-Civil Code-950)
១- នារីពុំអាចរៀបអាពាហ៍ពិពាហ៍ថ្មីទៀតបានឡើយ ប្រសិនបើអំឡុងពេល ១២០ (មួយរយម្ភៃ) ថ្ងៃ ពុំទាន់បានកន្លងផុត គិតចាប់ពីថ្ងៃដែលអាពាហ៍ពិពាហ៍មុន ត្រូវបានរំលាយ ឬ លុបចោល ។
២- បញ្ញត្តិនៃកថាខណ្ឌទី ១ ខាងលើនេះ មិនត្រូវយកមកអនុវត្តឡើយ ចំពោះករណីដែលនារីមានផ្ទៃពោះនៅមុនពេលដែលអាពាហ៍ពិពាហ៍មុនត្រូវបានរំលាយ ឬ លុបចោល ហើយបានសម្រាលកូន ឬ ចំពោះករណីដែលមានលិខិតបញ្ជាក់ពីការគ្មានផ្ទៃពោ
ហើយបានសម្រាលកូន ឬ ចំពោះករណីដែលមានលិខិតបញ្ជាក់ពីការគ្មានផ្ទៃពោះពីវេជ្ជបណ្ឌិត ។
- ច្បាប់ស្តីពីឯកពន្ធភាព, មាត្រា 4 (915-article-4)
ទ្វេពន្ធភាពជាចំណងអាពាហ៍ពិពាហ៍ដែលបុរសមានប្រពន្ធពីរ ឬស្រ្តីមានប្តីពីរ ៖
ត្រូវចាត់ទុកថាមានពិរុទ្ធក្នុងបទទ្វេពន្ធភាព បុរស ឬ ស្រ្តីដែលមានចំណងអាពាហ៍ពិពាហ៍ពីមុនមិនទាន់រលាយនៅឡើយ ហើយទៅចុះបញ្ជីអាពាហ៍ពិពាហ៍ថ្មីមួយទៀត ៖
អ្នកសមគំនិតត្រូវចោទទោសដូចគ្នា ៖

QUESTION: តើភាគីដែលរងការខូចខាតដោយសារការផ្តាច់ការភ្ជាប់ពាក្យដោយគ្មានមូលហេតុត្រឹមត្រូវអាចទាមទារសំណងបានដែរឬទេ?
Total answer pipeline: 26.38 s
Retrieval search: 0.60 s
Article selection 1: 6.16 s | prompt 6799 bytes | usage {'prompt_token_count': 2337, 'candidates_token_count': 15, 'total_token_count': 2352}
Article selection 2: 5.03 s | prompt 6573 bytes | usage {'prompt_token_count': 2261, 'candidates_token_count': 11, 'total_token_count': 2272}
Article selection 3: 4.67 s | prompt 5561 bytes | usage {'prompt_token_count': 1924, 'candidates_token_count': 9, 'total_token_count': 1933}
LLM answer 4: 9.90 s | prompt 3735 bytes | usage {'prompt_token_count': 1140, 'candidates_token_count': 151, 'total_token_count': 1291}
Context preparation and validation: 0.01 s
ANSWER
ប្រសិនបើភាគីណាម្ខាងបដិសេធកំជាប់ពាក្យដែលបានភ្ជាប់រវាងភាគី ដោយគ្មានមូលហេតុត្រឹមត្រូវ ភាគីម្ខាងទៀតអាចទាមទារសំណងនៃការខូចខាតដែលកើតឡើងដោយសារការបដិសេធនោះបាន។

យោង៖ មាត្រា 946 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1140, 'candidates_token_count': 151, 'total_token_count': 1291}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 946 (core-Civil Code-946)
ក្នុងករណីដែលភាគីណាម្ខាងបានបដិសេធកំជាប់ពាក្យដែលបានភ្ជាប់រវាងភាគីចោល ដោយគ្មានមូលហេតុត្រឹមត្រូវ ភាគីម្ខាងទៀតអាចទាមទារសំណងនៃការខូចខាតដែលកើតឡើងដោយសារការបដិសេធចោលនោះបាន ។

QUESTION: តើការមិនបង់អាហារកាតព្វកិច្ចតាមសេចក្តីសម្រេចរបស់តុលាការជាបទល្មើសអ្វី?
Total answer pipeline: 28.83 s
Retrieval search: 0.57 s
Article selection 1: 5.88 s | prompt 6675 bytes | usage {'prompt_token_count': 2385, 'candidates_token_count': 7, 'total_token_count': 2392}
Article selection 2: 6.14 s | prompt 6906 bytes | usage {'prompt_token_count': 2489, 'candidates_token_count': 13, 'total_token_count': 2502}
LLM answer 3: 16.24 s | prompt 6986 bytes | usage {'prompt_token_count': 2366, 'candidates_token_count': 204, 'total_token_count': 2570}
Context preparation and validation: 0.01 s
ANSWER
ការមិនបង់អាហារកាតព្វកិច្ចតាមសេចក្តីសម្រេចរបស់តុលាការ ដោយមិនព្រមបង់ក្នុងរយៈពេល ២ ខែយ៉ាងតិច ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀលទៅ ២.០០០.០០០ រៀល។

យោង៖ មាត្រា 324 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2366, 'candidates_token_count': 204, 'total_token_count': 2570}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 324 (core-Criminal Code-324)
ការមិនគោរពតាមសេចក្តីសម្រេចស្ថាពររបស់តុលាការ ដោយមិនព្រមបង់ ក្នុងរយៈពេល ២ (ពីរ) ខែ យ៉ាងតិច នូវអាហារកាតព្វកិច្ចដល់សហព័ទ្ធ ឬអតីត សហព័ទ្ធរបស់ខ្លួន ដល់កូនជាអនីតិជន ដល់បច្ឆាញាតិ ឬបុព្វញាតិ ឬដល់ញាតិ ផេ្សងទៀតរបស់ខ្លួននោះ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល ។

QUESTION: តើបុគ្គលដែលចង់លែងលះដោយស្របច្បាប់ត្រូវដាក់ពាក្យសុំលែងលះទៅស្ថាប័នណា?
Total answer pipeline: 27.76 s
Retrieval search: 0.65 s
Article selection 1: 6.35 s | prompt 6745 bytes | usage {'prompt_token_count': 2468, 'candidates_token_count': 13, 'total_token_count': 2481}
Article selection 2: 5.71 s | prompt 6795 bytes | usage {'prompt_token_count': 2461, 'candidates_token_count': 9, 'total_token_count': 2470}
Article selection 3: 4.90 s | prompt 4580 bytes | usage {'prompt_token_count': 1642, 'candidates_token_count': 15, 'total_token_count': 1657}
LLM answer 4: 10.13 s | prompt 6976 bytes | usage {'prompt_token_count': 2318, 'candidates_token_count': 84, 'total_token_count': 2402}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលដែលចង់លែងលះដោយស្របច្បាប់ត្រូវដាក់ពាក្យសុំលែងលះទៅតុលាការដែលមានសមត្ថកិច្ច។

យោង៖ មាត្រា 982 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2318, 'candidates_token_count': 84, 'total_token_count': 2402}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 982 (core-Civil Code-982)
១- ពាក្យបណ្តឹងលែងលះគ្នា អាចដាក់ទៅតុលាការដែលមានសមត្ថកិច្ច ដោយយោងតាមបញ្ញត្តិមាត្រា ១០ (សមត្ថកិច្ចសាលាជម្រះក្តីពិសេសលើរឿងក្តីលែងលះគ្នា និង រឿងក្តីអំពីបុត្តភាព) នៃក្រមនីតិវិធីរដ្ឋប្បវេណីបាន ។
២- ភាគីអាចដាក់ពាក្យសុំលែងលះគ្នា ទៅក្រុមប្រឹក្សាឃុំសង្កាត់ ខាងលំនៅឋាន ឬ ទីសំណាក់ ដូចបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ និង ទី ៣ នៃមាត្រា ១០ (សមត្ថកិច្ចសាលាជម្រះក្តីពិសេសលើរឿ
ូលឱ្យសះជាគ្នាបានទេ ត្រូវចាត់ទុកថាមានពាក្យបណ្តឹងលែងលះគ្នា ហើយក្រុមប្រឹក្សាឃុំសង្កាត់ ត្រូវបញ្ជូនពាក្យបណ្តឹងនោះ ទៅតុលាការជាបន្ទាន់ ។

QUESTION: តើរដ្ឋធម្មនុញ្ញកម្ពុជាធានាសិទ្ធិសេរីភាពបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋដែរឬទេ?
Total answer pipeline: 52.48 s
Retrieval search: 0.70 s
Article selection 1: 6.16 s | prompt 6892 bytes | usage {'prompt_token_count': 2435, 'candidates_token_count': 11, 'total_token_count': 2446}
Article selection 2: 5.29 s | prompt 6545 bytes | usage {'prompt_token_count': 2310, 'candidates_token_count': 11, 'total_token_count': 2321}
Article selection 3: 4.61 s | prompt 4791 bytes | usage {'prompt_token_count': 1695, 'candidates_token_count': 13, 'total_token_count': 1708}
LLM answer 4: 35.71 s | prompt 6177 bytes | usage {'prompt_token_count': 2019, 'candidates_token_count': 623, 'total_token_count': 2642}
Context preparation and validation: 0.00 s
ANSWER
រដ្ឋធម្មនុញ្ញកម្ពុជាធានាសិទ្ធិសេរីភាពបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋ ដោយមានសេរីភាពខាងការបញ្ចេញមតិ សេរីភាពខាងសារពត៌មាន សេរីភាពខាងការបោះពុម្ពផ្សាយ និងសេរីភាពខាងការប្រជុំ។ ការប្រើសិទ្ធិសេរីភាពបញ្ចេញមតិត្រូវប្រព្រឹត្តតាមលក្ខខ័ណ្ឌកំណត់ក្នុងច្បាប់ និងមិនត្រូវរំលោភ ឬប៉ះពាល់ដល់កិត្តិយសអ្នកដទៃ ទំនៀមទម្លាប់ល្អរបស់សង្គម សណ្តាប់ធ្នាប់សាធារណៈ និងសន្តិសុខជាតិ។ ច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធីក៏មានគោលបំណងធានាការការពារសេរីភាពខាងការបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋតាមរយៈការធ្វើបាតុកម្មដោយសន្តិវិធីដែរ។ ច្បាប់ស្តីពីរបបសារពត៌មានក៏ធានានូវសេរីភាពសារពត៌មាន និងសេរីភាពខាងការបោះពុម្ពផ្សាយតាមរយៈមាត្រា ៣១ និងមាត្រា ៤១ នៃរដ្ឋធម្មនុញ្ញ។

យោង៖ មាត្រា 41 នៃរដ្ឋធម្មនុញ្ញ។ មាត្រា 2 នៃច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី។ មាត្រា 1 នៃច្បាប់ស្តីពីរបបសារពត៌មាន។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2019, 'candidates_token_count': 623, 'total_token_count': 2642}
SELECTED SOURCES

- រដ្ឋធម្មនុញ្ញ, មាត្រា 41 (core-Constitution-41)
ប្រជាពលរដ្ឋខ្មែរមានសេរីភាពខាងការបញ្ចេញមតិរបស់ខ្លួន សេរីភាពខាងសារពត៌មាន សេរីភាពខាងការបោះពុម្ពផ្សាយ សេរីភាពខាងការប្រជុំ ។ ជនណាក៏ដោយមិនអាចឆ្លៀតប្រើសិទ្ធិនេះ ដោយរំលោភនាំឲ្យប៉ះពាល់ដល់ កិត្តិយសរបស់អ្នកដទៃ ដល់ទំនៀមទម្លាប់ល្អរបស់សង្គម ដល់សណ្តាប់ធ្នាប់សាធារណៈ និងដល់សន្តិសុខជាតិបានឡើយ ។
របបសារពត៌មាន ត្រូវរៀបចំឡើងដោយច្បាប់ ។
- ច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី, មាត្រា 2 (557-article-2)
ច្បាប់នេះ មានគោលបំណង ធានាការការពារសេរីភាពខាងការបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋខ្មែរ តាមរយៈការធ្វើបាតុកម្មដោយសន្តិវិធី ប៉ុន្តែមិនត្រូវជ្រៀតជ្រែកប្រើសិទ្ធិនេះ ដោយរំលោភ នាំឱ្យប៉ះពាល់ដល់សិទ្ធិសេរីភាព និង កិត្តិយសរបស់អ្នកដទៃ ដល់ទំនៀមទម្លាប់ល្អរបស់សង្គមជាតិ ដល់សណ្តាប់ធ្នាប់សាធារណៈ និងដល់សន្តិសុខជាតិឡើយ ៖
- ច្បាប់ស្តីពីរបបសារពត៌មាន, មាត្រា 1 (1446-article-1)
ច្បាប់នេះកំណត់របបសារព័ត៌មាននិងធានានូវសេរីភាពសារព័ត៌មាន និង
សេរីភាពខាងការបោះពុម្ពផ្សាយឲ្យបានសមស្របតាមមាត្រា ៣១ និងមាត្រា ៤១ នៃរដ្ឋធម្មនុញ្ញនៃ
ព្រះរាជាណាចក្រកម្ពុជា ៖

QUESTION: តើរដ្ឋធម្មនុញ្ញកម្ពុជាកំណត់ការអប់រំដោយឥតគិតថ្លៃនៅសាលារដ្ឋយ៉ាងតិចប៉ុន្មានឆ្នាំ?
Total answer pipeline: 19.17 s
Retrieval search: 0.60 s
Article selection 1: 6.52 s | prompt 7007 bytes | usage {'prompt_token_count': 2483, 'candidates_token_count': 9, 'total_token_count': 2492}
Article selection 2: 5.24 s | prompt 6940 bytes | usage {'prompt_token_count': 2527, 'candidates_token_count': 6, 'total_token_count': 2533}
LLM answer 3: 6.81 s | prompt 3277 bytes | usage {'prompt_token_count': 1007, 'candidates_token_count': 83, 'total_token_count': 1090}
Context preparation and validation: 0.00 s
ANSWER
រដ្ឋធម្មនុញ្ញកំណត់ការអប់រំដោយឥតគិតថ្លៃនៅសាលារដ្ឋយ៉ាងតិចប្រាំបួនឆ្នាំ។

យោង៖ មាត្រា 68 នៃរដ្ឋធម្មនុញ្ញ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1007, 'candidates_token_count': 83, 'total_token_count': 1090}
SELECTED SOURCES

- រដ្ឋធម្មនុញ្ញ, មាត្រា 68 (core-Constitution-68)
រដ្ឋផ្តល់កិច្ចការអប់រំផ្នែកបឋម និងមធ្យមសិក្សានៅសាលារៀនសាធារណៈ សំរាប់ប្រជាពលរដ្ឋគ្រប់រូបដោយឥតបង់ថ្លៃ ។
ប្រជាពលរដ្ឋ ត្រូវបានទទួលការអប់រំយ៉ាងតិចប្រាំបួនឆ្នាំ ។
រដ្ឋជួយផ្សព្វផ្សាយនិងលើកតំកើងសាលាបាលីនិងពុទ្ធិកសិក្សា។

QUESTION: តើរដ្ឋធម្មនុញ្ញកម្ពុជាហាមឃាត់ការធ្វើទារុណកម្មលើជនជាប់ចោទដែរឬទេ?
Total answer pipeline: 21.74 s
Retrieval search: 0.49 s
Article selection 1: 5.95 s | prompt 6720 bytes | usage {'prompt_token_count': 2461, 'candidates_token_count': 11, 'total_token_count': 2472}
Article selection 2: 6.21 s | prompt 7139 bytes | usage {'prompt_token_count': 2584, 'candidates_token_count': 9, 'total_token_count': 2593}
LLM answer 3: 9.06 s | prompt 6877 bytes | usage {'prompt_token_count': 2296, 'candidates_token_count': 78, 'total_token_count': 2374}
Context preparation and validation: 0.02 s
ANSWER
បាទ/ចាស រដ្ឋធម្មនុញ្ញកម្ពុជាហាមឃាត់ការធ្វើទារុណកម្មលើជនជាប់ចោទ។

យោង៖ មាត្រា 38 នៃរដ្ឋធម្មនុញ្ញ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2296, 'candidates_token_count': 78, 'total_token_count': 2374}
SELECTED SOURCES

- រដ្ឋធម្មនុញ្ញ, មាត្រា 38 (core-Constitution-38)
ច្បាប់រ៉ាប់រងមិនឲ្យមានការរំលោភបំពានលើរូបរាងកាយបុគ្គលណាមួយឡើយ ។
ច្បាប់ការពារជីវិត កិត្តិយស និងសេចក្តីថ្លៃថ្នូររបស់ប្រជាពលរដ្ឋ ។ ការចោទប្រកាន់ ការចាប់ខ្លួន ការឃាត់ខ្លួន ឬការឃុំខ្លួនជនណាមួយ នឹងអាចធ្វើទៅកើត លុះត្រាតែអនុវត្តត្រឹមត្រូវតាម បញ្ញត្តិច្បាប់ ។
ការបង្ខិតបង្ខំ ការធ្វើបាបលើរូបរាងកាយ ឬប្រព្រឹត្តិកម្មណាមួយ ដែលបន្ថែមទម្ងន់ទណ្ឌ
្តក្តី មិនត្រូវទុកជាភស្តុតាងនៃពិរុទ្ធភាពទេ ។
វិមតិសង្ស័យ ត្រូវបានជាប្រយោជន៍ដល់ជនជាប់ចោទ ។
ជនជាប់ចោទណាក៏ដោយ ត្រូវទុកជាមនុស្សឥតទោស ដរាបណា តុលាការមិនទាន់កាត់ទោសជាស្ថាពរ ។
ជនគ
