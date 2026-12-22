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
Total answer pipeline: 22.81 s
Retrieval search: 0.46 s
Article selection 1: 8.86 s | prompt 6870 bytes | usage {'prompt_token_count': 2522, 'candidates_token_count': 11, 'total_token_count': 2533}
Article selection 2: 6.64 s | prompt 6844 bytes | usage {'prompt_token_count': 2514, 'candidates_token_count': 23, 'total_token_count': 2537}
LLM answer 3: 6.85 s | prompt 4709 bytes | usage {'prompt_token_count': 1566, 'candidates_token_count': 65, 'total_token_count': 1631}
Context preparation and validation: 0.01 s
ANSWER
ត្រូវជូនដំណឹងយ៉ាងហោចណាស់ ៥ ថ្ងៃមុនពេលធ្វើបាតុកម្ម។

យោង៖ មាត្រា 7 នៃច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1566, 'candidates_token_count': 65, 'total_token_count': 1631}
SELECTED SOURCES

- ច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី, មាត្រា 7 (557-article-7)
លិខិតជូនដំណឹងត្រូវដាក់នៅសាលារាជធានី ឬ សាលាខេត្ត យ៉ាងហោចណាស់ប្រាំ (៥) ថ្ងៃ នៃថ្ងៃធ្វើការមុនពេលកំណត់ នៃការធ្វើបាតុកម្មដោយសន្តិវិធី ៖

QUESTION: តាមច្បាប់ស្តីពីការងារ តើរយៈពេលធ្វើការអតិបរមាក្នុងមួយថ្ងៃមានប៉ុន្មានម៉ោង?
Total answer pipeline: 42.26 s
Retrieval search: 0.47 s
Article selection 1: 5.78 s | prompt 7125 bytes | usage {'prompt_token_count': 2520, 'candidates_token_count': 15, 'total_token_count': 2535}
Article selection 2: 5.54 s | prompt 6993 bytes | usage {'prompt_token_count': 2495, 'candidates_token_count': 6, 'total_token_count': 2501}
LLM answer 3: 30.46 s | prompt 6828 bytes | usage {'prompt_token_count': 2232, 'candidates_token_count': 522, 'total_token_count': 2754}
Context preparation and validation: 0.00 s
ANSWER
ថិរវេលាធ្វើការធម្មតាមិនត្រូវឱ្យលើសពីប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ឬសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍។ អាចបន្ថែមរហូតដល់ប្រាំបួនម៉ោងក្នុងមួយថ្ងៃ ប៉ុន្តែមិនត្រូវឱ្យលើសពីសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍។ ការចែកម៉ោងធ្វើការក្នុងសប្តាហ៍ដែលត្រូវធ្វើការតែ៤៨ម៉ោង អាចបន្ថែមលើពេលវេលាធម្មតាមិនលើសពីមួយម៉ោងក្នុងមួយថ្ងៃ។ ចំពោះមុខរបរខ្លះ អាចបន្ថែមយ៉ាងច្រើនពីរម៉ោងលើថិរវេលាប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ដើម្បីជាពេលបញ្ចូលខ្លួននៅកន្លែងធ្វើការ។ ការងារពេលយប់ត្រូវឱ្យឈ្នួលតាមអត្រាដែលកំណត់ក្នុងមាត្រា ១៣៩ នៃច្បាប់នេះ។

យោង៖ មាត្រា 137 និង 194 និង 141 និង 196 និង 144 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2232, 'candidates_token_count': 522, 'total_token_count': 2754}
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
- ច្បាប់ស្តីពីការងារ, មាត្រា 144 (1231-article-145)
ពាក្យថាយប់ក្នុងច្បាប់នេះមានន័យថា រយៈពេលដប់មួយម៉ោងបន្តបន្ទាប់គ្នាយ៉ាងតិចដោយក្នុងនោះត្រូវមានពេល ពីម៉ោង ២២ ទៅម៉ោង ៥ ផងដែរ ៖
ក្រៅពីការងារបន្តបន្ទាប់ដែលក្រុមកម្មករផ្លាស់វេនគ្នានៅក្នុងការងារ ជួនថ្ងៃ ជួនយប់ ការងារនៃសហគ្រាសអាចមានធ្វើមួយផ្នែកនៃពេលវេលាយប់ជានិច្ច ៖ ការងារពេលយប់ត្រូវឱ្យឈ្នួលតាមអត្រាដែលកំណត់ក្នុង មាត្រា១៣៩ នៃច្បាប់នេះ ៖

QUESTION: តាមច្បាប់ស្តីពីការងារ តើរយៈពេលធ្វើការអតិបរមាក្នុងមួយសប្តាហ៍មានប៉ុន្មានម៉ោង?
Total answer pipeline: 21.10 s
Retrieval search: 0.58 s
Article selection 1: 5.61 s | prompt 6639 bytes | usage {'prompt_token_count': 2379, 'candidates_token_count': 9, 'total_token_count': 2388}
Article selection 2: 5.33 s | prompt 6590 bytes | usage {'prompt_token_count': 2296, 'candidates_token_count': 6, 'total_token_count': 2302}
LLM answer 3: 9.58 s | prompt 6334 bytes | usage {'prompt_token_count': 2071, 'candidates_token_count': 96, 'total_token_count': 2167}
Context preparation and validation: 0.00 s
ANSWER
តាមច្បាប់ស្តីពីការងារ ថេរវេលាធ្វើការពេញលេញមិនត្រូវឱ្យលើសពី ៤៨ម៉ោងក្នុងមួយសប្តាហ៍ឡើយ។

យោង៖ មាត្រា 137 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2071, 'candidates_token_count': 96, 'total_token_count': 2167}
SELECTED SOURCES

- ច្បាប់ស្តីពីការងារ, មាត្រា 137 (1231-article-138)
ក្នុងគ្រឹះស្ថានប្រភេទណាក៏ដោយ ទោះបីគ្រឹះស្ថាននោះមានលក្ខណៈជាការសិក្សាវជ្ជាជីវៈ ឬកិច្ចកុសល ព្រមទាំងនៅក្នុងមុខវិជ្ជាជីវៈសេរីក៏ដោយ ថេរវេលាធ្វើការពេញលេញនៃកម្មករនិយោជិតទាំងពីរភេទមិនត្រូវឱ្យលើសពី ប្រាំបីម៉ោងក្នុងមួយថ្ងៃ ឬសែសិបប្រាំបីម៉ោងក្នុងមួយសប្តាហ៍ឡើយ ៖

QUESTION: តើកម្មការិនីមានសិទ្ធិឈប់សម្រាកលំហែមាតុភាពរយៈពេលប៉ុន្មានថ្ងៃ?
Total answer pipeline: 22.37 s
Retrieval search: 0.47 s
Article selection 1: 6.03 s | prompt 6992 bytes | usage {'prompt_token_count': 2498, 'candidates_token_count': 11, 'total_token_count': 2509}
Article selection 2: 6.21 s | prompt 6804 bytes | usage {'prompt_token_count': 2438, 'candidates_token_count': 9, 'total_token_count': 2447}
LLM answer 3: 9.65 s | prompt 7084 bytes | usage {'prompt_token_count': 2370, 'candidates_token_count': 65, 'total_token_count': 2435}
Context preparation and validation: 0.01 s
ANSWER
កម្មការិនីមានសិទ្ធិឈប់សម្រាកលំហែមាតុភាពចំនួន ៩០ថ្ងៃ។

យោង៖ មាត្រា 40 នៃច្បាប់ស្តីពីលក្ខន្តិកៈមន្ត្រីរាជការ នៃក្រុមនីតិប្បញ្ញត្តិ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2370, 'candidates_token_count': 65, 'total_token_count': 2435}
SELECTED SOURCES

- ច្បាប់ស្តីពីលក្ខន្តិកៈមន្ត្រីរាជការ នៃក្រុមនីតិប្បញ្ញត្តិ, មាត្រា 40 (1008-article-40)
អ្នករាជការមានសិទ្ធិឈប់សម្រាកប្រចាំឆ្នាំចំនួន ១៥ថ្ងៃ បន្ថែមពីលើថ្ងៃឈប់ សម្រាកដែលកំណត់ដោយរាជរដ្ឋាភិបាល ។
អ្នករាជការនារី មានសិទ្ធិឈប់សម្រាកលំហែមាតុភាពចំនួន ៩០ថ្ងៃ ។
អ្នករាជការដែលមានជម្ងឺអាចត្រូវបានអនុញ្ញាតច្បាប់ឱ្យឈប់សម្រាកពីការងារ ។

QUESTION: តើនិយោជកមានសិទ្ធិដាក់ពិន័យកម្មករនិយោជិតជាប្រាក់ដែរឬទេ?
Total answer pipeline: 19.87 s
Retrieval search: 0.53 s
Article selection 1: 6.64 s | prompt 6892 bytes | usage {'prompt_token_count': 2419, 'candidates_token_count': 26, 'total_token_count': 2445}
Article selection 2: 5.80 s | prompt 6762 bytes | usage {'prompt_token_count': 2357, 'candidates_token_count': 9, 'total_token_count': 2366}
LLM answer 3: 6.89 s | prompt 4295 bytes | usage {'prompt_token_count': 1302, 'candidates_token_count': 83, 'total_token_count': 1385}
Context preparation and validation: 0.01 s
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
Total answer pipeline: 20.21 s
Retrieval search: 0.75 s
Article selection 1: 5.52 s | prompt 6819 bytes | usage {'prompt_token_count': 2370, 'candidates_token_count': 7, 'total_token_count': 2377}
Article selection 2: 5.87 s | prompt 7019 bytes | usage {'prompt_token_count': 2469, 'candidates_token_count': 10, 'total_token_count': 2479}
LLM answer 3: 8.05 s | prompt 6799 bytes | usage {'prompt_token_count': 2157, 'candidates_token_count': 65, 'total_token_count': 2222}
Context preparation and validation: 0.01 s
ANSWER
រយៈពេលសាកល្បងការងារអតិបរមាសម្រាប់និយោជិតធម្មតាគឺមួយខែ។

យោង៖ មាត្រា 73 នៃច្បាប់ស្តីពីការងារ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2157, 'candidates_token_count': 65, 'total_token_count': 2222}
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
Total answer pipeline: 23.04 s
Retrieval search: 0.59 s
Article selection 1: 6.23 s | prompt 6888 bytes | usage {'prompt_token_count': 2605, 'candidates_token_count': 11, 'total_token_count': 2616}
Article selection 2: 6.03 s | prompt 6864 bytes | usage {'prompt_token_count': 2527, 'candidates_token_count': 8, 'total_token_count': 2535}
LLM answer 3: 10.16 s | prompt 7076 bytes | usage {'prompt_token_count': 2427, 'candidates_token_count': 103, 'total_token_count': 2530}
Context preparation and validation: 0.02 s
ANSWER
តាមច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015) អាយុអប្បបរមាសម្រាប់បណ្ណបើកបរប្រភេទ ខ គឺ ១៨ ឆ្នាំ។

យោង៖ មាត្រា 41 នៃច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015)។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2427, 'candidates_token_count': 103, 'total_token_count': 2530}
SELECTED SOURCES

- ច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015), មាត្រា 41 (148-article-41)
មន្ត្រីក្រសួងសាធារណការ និងដឹកជញ្ជូន ៖
២- ជនពិការមានសិទ្ធិបើកបរយានយន្តពិសេសសម្រាប់តែជនពិការ និងកែច្នៃនៃកាតចេញបណ្ណបើកបរសម្រាប់ជនពិការ ត្រូវកំណត់ដោយប្រកាសរបស់រដ្ឋមន្ត្រីក្រសួងសាធារណការ និងដឹកជញ្ជូន ៖
៣- អាយុអ្នកបើកបរត្រូវកំណត់តាមប្រភេទបណ្ណបើកបរ ដូចខាងក្រោម ៖
- អាយុ ១៦ (ដប់ប្រាំមួយ) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ ក១
- អាយុ ១៨ (ដប់ប្រាំបី) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ ក២ និង ខ
- អាយុ ២២ (ម្ភៃពីរ) ឆ្នាំ យ៉ាងតិច ចំពោះប្រភេទ គ និង ឃ១
- អាយុ ២៤ (ម្ភៃប

QUESTION: តើការប្រើប្រាស់ផ្លាកលេខរថយន្តក្លែងក្លាយត្រូវផ្តន្ទាទោសដូចម្តេច?
Total answer pipeline: 29.49 s
Retrieval search: 0.85 s
Article selection 1: 6.23 s | prompt 6639 bytes | usage {'prompt_token_count': 2486, 'candidates_token_count': 13, 'total_token_count': 2499}
Article selection 2: 6.61 s | prompt 6742 bytes | usage {'prompt_token_count': 2501, 'candidates_token_count': 16, 'total_token_count': 2517}
Article selection 3: 6.60 s | prompt 6558 bytes | usage {'prompt_token_count': 2439, 'candidates_token_count': 13, 'total_token_count': 2452}
LLM answer 4: 9.19 s | prompt 4270 bytes | usage {'prompt_token_count': 1479, 'candidates_token_count': 121, 'total_token_count': 1600}
Context preparation and validation: 0.01 s
ANSWER
ការប្រើប្រាស់ផ្លាកលេខរថយន្តក្លែងក្លាយត្រូវផ្តន្ទាទោសតាមបទប្បញ្ញត្តិមាត្រា ៦៣០ នៃក្រមព្រហ្មទណ្ឌ។

យោង៖ មាត្រា 77 នៃច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015)។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1479, 'candidates_token_count': 121, 'total_token_count': 1600}
SELECTED SOURCES

- ច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក (2015), មាត្រា 77 (148-article-76)
ជនណាបើកបរយានជិះ ដោយប្រើប្រាស់ប័ណ្ណបើកបរ ប័ណ្ណសម្គាល់យានជិះ ផ្លាកលេខ សម្គាល់យានជិះ ឬលិខិតអនុញ្ញាតផ្សេងៗដោយដឹងថាជារបស់ក្លែងក្លាយ ត្រូវផ្តន្ទាទោសតាម បទប្បញ្ញត្តិមាត្រា ៦៣០ (បទប្រើប្រាស់ឯកសារសាធារណៈក្លែង) នៃក្រមព្រហ្មទណ្ឌ ៖

QUESTION: តាមច្បាប់ស្តីពីចរាចរណ៍ផ្លូវគោក តើអ្នកបើកបរត្រូវរក្សាគម្លាតពីយានយន្តខាងមុខយ៉ាងដូចម្តេច?
Total answer pipeline: 22.27 s
Retrieval search: 0.59 s
Article selection 1: 6.20 s | prompt 6859 bytes | usage {'prompt_token_count': 2565, 'candidates_token_count': 7, 'total_token_count': 2572}
Article selection 2: 6.18 s | prompt 6810 bytes | usage {'prompt_token_count': 2505, 'candidates_token_count': 6, 'total_token_count': 2511}
LLM answer 3: 9.29 s | prompt 2597 bytes | usage {'prompt_token_count': 787, 'candidates_token_count': 142, 'total_token_count': 929}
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
Total answer pipeline: 14.89 s
Retrieval search: 0.61 s
Article selection 1: 6.31 s | prompt 6496 bytes | usage {'prompt_token_count': 2439, 'candidates_token_count': 26, 'total_token_count': 2465}
Article selection 2: 5.18 s | prompt 6540 bytes | usage {'prompt_token_count': 2429, 'candidates_token_count': 8, 'total_token_count': 2437}
LLM answer 3: 2.78 s | prompt 3922 bytes | usage {'prompt_token_count': 1263, 'candidates_token_count': 5, 'total_token_count': 1268}
Context preparation and validation: 0.00 s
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
{"source_ids":[1,2,3,4,5,6,7,8,9,10]}
ARTICLE SELECTION
{"source_ids": [7]}
LLM ANSWER
{"claims":[]}
RETRIEVED CONTEXT
ប្រភព 1: ច្បាប់ស្តីពី ស្ថានទម្ងន់ទោស នៃបទឧក្រិដ្ឋ
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 6
អំពើប្លន់ ជាការប្លន់និងជាការលួចយកទ្រព្យសម្បត្តិអ្នកផង តាម គ្រប់រូបភាព ដោយផ្ទាល់ក្តី ដោយប្រយោលក្តី ក្នុងបំណងយកមកធ្វើជាហត្ថសិទ្ធិរបស់ខ្លួន ៖
ជនណាដែលបានលួច ឬប៉ុនប៉ងលួចជនណាម្នាក់ទៀតដោយមាន ស្ថានទម្ងន់ទោសណាមួយដូចខាងក្រោម :
-ការលួចធ្វើដោយអំពើហិង្សាមានអាវុធ ឬអត់អាវុធ បណ្តាលឬមិន បណ្តាលឱ្យមានរបួស
-ឬការលួចនោះបានធ្វើឡើងដោយមានគ្នាច្រើន ឬដោយការកាត់ គាស់ទ្វារ របង បង្អួចជាដើម ត្រូវផ្ដន្ទាទោសពីបទឧក្រិដ្ឋប្លន់ ហើយត្រូវផ្ដន្ទាទោសដា
ចជាដើម ត្រូវផ្ដន្ទាទោសពីបទឧក្រិដ្ឋប្លន់ ហើយត្រូវផ្ដន្ទាទោសដាក់ ពន្ធនាគារពី ៥ឆ្នាំ ទៅ ១០ឆ្នាំ ៖
-ការលួចធ្វើដោយអំពើហិង្សាមានអាវុធក្តី ឬអត់អាវុធក្តី បណ្តាល ឱ្យស្លាប់បាត់បង់ជីវិត ក្រុមគ្រួសារ ឬអ្នកការពារ អ្នកថែរក្សា ត្រូវចោទទោសពីបទឧក្រិដ្ឋ ឃាតកម្មគិតទុកជាមុន ហើយត្រូវផ្ដន្ទាទោសដាក់ពន្ធនាគារកម្រិតឡើយពី ១៥ឆ្នាំ ទៅ ២០ឆ្នាំ ឬអស់មួយជីវិត ៖

QUESTION: តាមក្រមព្រហ្មទណ្ឌ តើបទមនុស្សឃាតដោយអចេតនាត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារប៉ុន្មានឆ្នាំ?
Total answer pipeline: 20.27 s
Retrieval search: 0.49 s
Article selection 1: 5.62 s | prompt 6680 bytes | usage {'prompt_token_count': 2476, 'candidates_token_count': 9, 'total_token_count': 2485}
Article selection 2: 5.52 s | prompt 6536 bytes | usage {'prompt_token_count': 2474, 'candidates_token_count': 7, 'total_token_count': 2481}
LLM answer 3: 8.63 s | prompt 6620 bytes | usage {'prompt_token_count': 2302, 'candidates_token_count': 88, 'total_token_count': 2390}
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
Total answer pipeline: 17.53 s
Retrieval search: 0.54 s
Article selection 1: 5.45 s | prompt 6484 bytes | usage {'prompt_token_count': 2483, 'candidates_token_count': 7, 'total_token_count': 2490}
Article selection 2: 5.65 s | prompt 6647 bytes | usage {'prompt_token_count': 2490, 'candidates_token_count': 6, 'total_token_count': 2496}
LLM answer 3: 5.89 s | prompt 2023 bytes | usage {'prompt_token_count': 603, 'candidates_token_count': 93, 'total_token_count': 696}
Context preparation and validation: 0.01 s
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
Total answer pipeline: 57.03 s
Retrieval search: 0.64 s
Article selection 1: 6.17 s | prompt 7061 bytes | usage {'prompt_token_count': 2580, 'candidates_token_count': 15, 'total_token_count': 2595}
Article selection 2: 5.91 s | prompt 6786 bytes | usage {'prompt_token_count': 2497, 'candidates_token_count': 11, 'total_token_count': 2508}
Article selection 3: 5.32 s | prompt 5865 bytes | usage {'prompt_token_count': 2138, 'candidates_token_count': 15, 'total_token_count': 2153}
LLM answer 4: 38.97 s | prompt 5869 bytes | usage {'prompt_token_count': 2012, 'candidates_token_count': 702, 'total_token_count': 2714}
Context preparation and validation: 0.01 s
ANSWER
ការទិញទ្រព្យសម្បត្តិដោយដឹងថាបានមកពីអំពើចោរកម្ម គឺជាអំពើទទួលផលចោរកម្ម។ អំពើទទួលផលចោរកម្មត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ២ ឆ្នាំទៅ ៥ ឆ្នាំ និងពិន័យជាប្រាក់ពី ៤.០០០.០០០ រៀលទៅ ១០.០០០.០០០ រៀល។ ប្រសិនបើអំពើទទួលផលចោរកម្មប្រព្រឹត្តឡើងជាទម្លាប់ ដោយប្រើប្រាស់ភាពងាយស្រួលដែលការប្រកបសកម្មភាពវិជ្ជាជីវៈផ្តល់ឱ្យ ឬជាក្រុមមានការចាត់តាំង ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ៥ ឆ្នាំទៅ ១០ ឆ្នាំ។ អតិបរមានៃទោសពិន័យអាចស្មើនឹងតម្លៃវត្ថុនៃអំពើទទួលផលចោរកម្ម។ ទ្រព្យសម្បត្តិដែលជាកម្មវត្ថុត្រូវបានសង្ស័យថាជាទ្រព្យសម្បត្តិពាក់ព័ន្ធនឹងបទល្មើស ត្រូវតែរឹបអូសតាមបញ្ញត្តិមាត្រា ៣០ថ្មី១ ឬមាត្រា ៣០ថ្មី២ នៃច្បាប់ស្តីពីការប្រឆាំងការសម្អាតប្រាក់ និងហិរញ្ញប្បទានភេរវកម្ម។

យោង៖ មាត្រា 399 និង 400 និង 401 និង 402 នៃក្រមព្រហ្មទណ្ឌ។ មាត្រា 30 នៃច្បាប់ស្តីពីការប្រឆាំងការសម្អាតប្រាក់ និងហិរញ្ញប្បទានភេរវកម្ម - វិសោធនកម្ម។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2012, 'candidates_token_count': 702, 'total_token_count': 2714}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 399 (core-Criminal Code-399)
អំពើទទួលផលចោរកម្ម គឺជាអំពើទទួល លាក់បំបាំង រក្សាទុក ឬបញ្ជូនវត្ថុ អ្វីមួយ ដោយដឹងថាវត្ថុនោះបានមកពីបទឧក្រិដ្ឋ ឬបទមជ្ឈិម ។
ត្រូវចាត់ទុកជាអំពើទទួលផលចោរកម្មផងដែរ :
១-អំពើធ្វើជាអន្តរការីដើម្បីបញ្ជូនវត្ថុអ្វីមួយ ដោយដឹងថារបស់នោះបានមកពី បទឧក្រិដ្ឋ ឬបទមជ្ឈិម ។
២-អំពើដែលបានទទួលផលពីផលនៃបទឧក្រិដ្ឋ ឬបទមជ្ឈិម ដោយបានដឹង ហេតុការណ៍ច្បាស់ ។
- ក្រមព្រហ្មទណ្ឌ, មាត្រា 400 (core-Criminal Code-400)
អំពើទទួលផលចោរកម្ម ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ២ (ពីរ) ឆ្នាំ ទៅ ៥ (ប្រាំ) ឆ្នាំ និងពិន័យជាប្រាក់ពី ៤.០០០.០០០ (បួនលាន) រៀល ទៅ ១០.០០០.០០០ (ដប់លាន) រៀល ។
- ក្រមព្រហ្មទណ្ឌ, មាត្រា 401 (core-Criminal Code-401)
អំពើទទួលផលចោរកម្ម ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ៥ (ប្រាំ) ឆ្នាំ ទៅ ១០ (ដប់) ឆ្នាំ កាលបើបទល្មើសនេះបានប្រព្រឹត្តឡើង :
១-ជាទម្លាប់ ។
២-ដោយប្រើប្រាស់ភាពងាយស្រួលដែលការប្រកបសកម្មភាពវិជ្ជាជីវៈផ្តល់ឱ្យ ។
៣-ជាក្រុមមានការចាត់តាំង ។
- ក្រមព្រហ្មទណ្ឌ, មាត្រា 402 (core-Criminal Code-402)
អតិបរមានៃទោសពិន័យ អាចស្មើនឹងតម្លៃវត្ថុនៃអំពើទទួលផលចោរកម្ម ។
- ច្បាប់ស្តីពីការប្រឆាំងការសម្អាតប្រាក់ និងហិរញ្ញប្បទានភេរវកម្ម - វិសោធនកម្ម, មាត្រា 30 (329-article-11)
ថ្មី៣.. ទ្រព្យសម្បត្តិរឹបអូស
នៅពេលណាដែលទ្រព្យសម្បត្តិដែលជាកម្មវត្ថុត្រូវបានសង្ស័យដោយសមហេតុផលថាជាទ្រព្យសម្បត្តិដែលពាក់ព័ន្ធនឹងបទល្មើសឬផលនៃបទល្មើស ត្រូវបានដាក់បញ្ចូលជាមួយទ្រព្យសម្បត្តិផ្សេងទៀតដែលមិនពាក់ព័ន្ធនឹងបទល្មើសឬផលនៃបទល្មើស ត្រូវតែរឹបអូសតាមបញ្ញត្តិ មាត្រា៣០ថ្មី១ (ការបង្កកនិងការឃាត់ទុកទ្រព្យសម្បត្តិរបស់បុគ្គល) ឬមាត្រា៣០ថ្មី២ (ការរឹប
កនិងការឃាត់ទុកទ្រព្យសម្បត្តិរបស់បុគ្គល) ឬមាត្រា៣០ថ្មី២ (ការរឹបអូសទ្រព្យសម្បត្តិ) នៃច្បាប់នេះ ត្រូវតែមិនលើសតម្លៃនៃទ្រព្យសម្បត្តិដែលជាកម្មវត្ថុត្រូវបានសង្ស័យ ដោយសមហ

QUESTION: តើការលួចថតសំឡេងសន្ទនាឯកជនរបស់អ្នកដទៃដោយគ្មានការយល់ព្រមជាបទល្មើសដែរឬទេ?
Total answer pipeline: 28.40 s
Retrieval search: 0.62 s
Article selection 1: 5.54 s | prompt 7069 bytes | usage {'prompt_token_count': 2540, 'candidates_token_count': 11, 'total_token_count': 2551}
Article selection 2: 6.55 s | prompt 6696 bytes | usage {'prompt_token_count': 2414, 'candidates_token_count': 11, 'total_token_count': 2425}
Article selection 3: 5.17 s | prompt 4627 bytes | usage {'prompt_token_count': 1673, 'candidates_token_count': 11, 'total_token_count': 1684}
LLM answer 4: 10.51 s | prompt 5764 bytes | usage {'prompt_token_count': 1912, 'candidates_token_count': 115, 'total_token_count': 2027}
Context preparation and validation: 0.01 s
ANSWER
ការលួចថតសំឡេងសន្ទនាឯកជនរបស់អ្នកដទៃដោយគ្មានការយល់ព្រម គឺជាបទល្មើសតាមមាត្រា ៣០១ នៃក្រមព្រហ្មទណ្ឌ។

យោង៖ មាត្រា 301 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1912, 'candidates_token_count': 115, 'total_token_count': 2027}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 301 (core-Criminal Code-301)
អំពើស្តាប់ ឬថតសំដីដែលនិយាយជាឯកជន ឬជាការសំងាត់ ដោយគ្មានការ យល់ព្រមពីបុគ្គលដែលមានការពាក់ព័ន្ធនោះ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល លើកលែងតែករណីដែលច្បាប់អនុញ្ញាត ។
ត្រូវបានសន្មតជាការព្រមព្រៀង ប្រសិនបើបុគ្គលដែលពាក់ព័ន្ធនេះបានទទួល ដំណឹងអំពីការស្តាប់ ឬថតហើយ បុគ្គលនោះមិនបានជំទាស់ទេនោះ ។

QUESTION: តើការថតរូបអ្នកដទៃនៅទីកន្លែងឯកជនដោយគ្មានការយល់ព្រមជាបទល្មើសដែរឬទេ?
Total answer pipeline: 29.40 s
Retrieval search: 0.60 s
Article selection 1: 6.01 s | prompt 6708 bytes | usage {'prompt_token_count': 2392, 'candidates_token_count': 11, 'total_token_count': 2403}
Article selection 2: 6.02 s | prompt 6638 bytes | usage {'prompt_token_count': 2413, 'candidates_token_count': 7, 'total_token_count': 2420}
LLM answer 3: 16.75 s | prompt 7151 bytes | usage {'prompt_token_count': 2413, 'candidates_token_count': 207, 'total_token_count': 2620}
Context preparation and validation: 0.01 s
ANSWER
ការថតរូបអ្នកដទៃនៅទីកន្លែងឯកជនដោយគ្មានការយល់ព្រម គឺជាបទល្មើស ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែ ទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀល ទៅ ២.០០០.០០០ រៀល លើកលែងតែករណីដែលច្បាប់អនុញ្ញាត។

យោង៖ មាត្រា 302 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2413, 'candidates_token_count': 207, 'total_token_count': 2620}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 302 (core-Criminal Code-302)
អំពើថតរូបភាពនៃបុគ្គលនៅក្នុងទីកន្លែងឯកជន ដោយគ្មានការព្រមព្រៀងពី បុគ្គលនេះទេ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និង ពិន័យជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល លើកលែងតែករណីដែលច្បាប់អនុញ្ញាត ។
ត្រូវបានសន្មតជាការព្រមព្រៀង ប្រសិនបើបុគ្គលដែលពាក់ព័ន្ធនេះបានទទួល ដំណឹងអំពីការថតហើយ បុគ្គលនេះមិនបានជំទាស់ទេនោះ ។

QUESTION: តើការការពារខ្លួនស្របច្បាប់ត្រូវបំពេញលក្ខខណ្ឌអ្វីខ្លះតាមក្រមព្រហ្មទណ្ឌ?
Total answer pipeline: 47.70 s
Retrieval search: 0.58 s
Article selection 1: 6.97 s | prompt 6935 bytes | usage {'prompt_token_count': 2471, 'candidates_token_count': 12, 'total_token_count': 2483}
Article selection 2: 7.38 s | prompt 6910 bytes | usage {'prompt_token_count': 2466, 'candidates_token_count': 14, 'total_token_count': 2480}
Article selection 3: 4.93 s | prompt 5234 bytes | usage {'prompt_token_count': 1859, 'candidates_token_count': 15, 'total_token_count': 1874}
LLM answer 4: 27.83 s | prompt 6989 bytes | usage {'prompt_token_count': 2248, 'candidates_token_count': 488, 'total_token_count': 2736}
Context preparation and validation: 0.01 s
ANSWER
ការការពារខ្លួនស្របច្បាប់ត្រូវមានលក្ខខណ្ឌ៖ បទល្មើសត្រូវចាត់ទុកថាត្រឹមត្រូវដោយការចាំបាច់ដើម្បីការពារខ្លួន ការពារអ្នកដទៃ ឬការពារទ្រព្យសម្បត្តិ ប្រឈមមុខនឹងការឈ្លានពានមួយដែលមិនត្រឹមត្រូវ បទល្មើស និងការឈ្លានពានត្រូវតែកើតឡើងក្នុងពេលជាមួយគ្នា ហើយគ្មានវិសមាមាត្រ។ ការការពារស្របច្បាប់ត្រូវមានលក្ខខណ្ឌ៖ បទល្មើសត្រូវបានចាត់ទុកថាត្រឹមត្រូវដោយការចាំបាច់ដើម្បីការពារខ្លួន ការពារអ្នកដទៃ ឬការពារទ្រព្យសម្បត្តិ ប្រឆាំងនឹងគ្រោះថ្នាក់ដែលកំពុងកើតមាន ឬដែលនឹងកើតមាន ហើយគ្មានវិសមាមាត្ររវាងមធ្យោបាយការពារនិងទម្ងន់នៃគ្រោះថ្នាក់។

យោង៖ មាត្រា 33 និង 35 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2248, 'candidates_token_count': 488, 'total_token_count': 2736}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 33 (core-Criminal Code-33)
បុគ្គលណាដែលប្រព្រឹត្តបទល្មើសក្នុងសភាពការពារស្របច្បាប់ មិនទទួលខុសត្រូវព្រហ្មទណ្ឌទេ ។
ការការពារស្របច្បាប់ ត្រូវមានលក្ខខណ្ឌដូចខាងក្រោមនេះ :
-បទល្មើសត្រូវចាត់ទុកថាត្រឹមត្រូវដោយការចាំបាច់ដើម្បីការពារខ្លួន ការពារអ្នកដទៃ ឬការពារទ្រព្យសម្បត្តិប្រឈមមុខនឹងការឈ្លានពានមួយដែលមិនត្រឹមត្រូវ
-បទល្មើស និងការឈ្លានពាន ត្រូវតែកើតឡើងក្នុងពេលជាមួយគ្នា និង
-គ្មានវិសមាមាត
- ក្រមព្រហ្មទណ្ឌ, មាត្រា 35 (core-Criminal Code-35)
បុគ្គលដែលស្ថិតនៅក្នុងការចាំបាច់ត្រូវតែប្រព្រឹត្តបទល្មើស មិនទទួលខុសត្រូវព្រហ្មទណ្ឌទេ ។
ស្ថានភាពចាំបាច់ត្រូវមានលក្ខខណ្ឌដូចខាងក្រោមនេះ :
-បទល្មើសត្រូវបានចាត់ទុកថា ត្រឹមត្រូវដោយការចាំបាច់ដើម្បីការពារខ្លួន ការពារអ្នកដទៃ ឬការពារទ្រព្យសម្បត្តិ ប្រឆាំងនឹងគ្រោះថ្នាក់ដែលកំពុងកើតមាន ឬដែលនឹងកើតមាន និង
-គ្មានវិសមាមាត្ររវាងមធ្យោបាយការពារនិងទម្ងន់នៃគ្រោះថ្នាក់ ។

QUESTION: តើប្រជាពលរដ្ឋមានសិទ្ធិវាយដំចោរដែលត្រូវបានចាប់ខ្លួនរួចហើយដែរឬទេ?
Total answer pipeline: 18.83 s
Retrieval search: 0.53 s
Article selection 1: 5.77 s | prompt 6931 bytes | usage {'prompt_token_count': 2500, 'candidates_token_count': 11, 'total_token_count': 2511}
Article selection 2: 7.20 s | prompt 7038 bytes | usage {'prompt_token_count': 2594, 'candidates_token_count': 17, 'total_token_count': 2611}
LLM answer 3: 5.33 s | prompt 6830 bytes | usage {'prompt_token_count': 2253, 'candidates_token_count': 5, 'total_token_count': 2258}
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
{"source_ids":[2,3,4]}
ARTICLE SELECTION
{"source_ids":[1,2,3,4,5,6]}
LLM ANSWER
{"claims":[]}
RETRIEVED CONTEXT
ប្រភព 1: រដ្ឋធម្មនុញ្ញ
មាត្រា: 38
ច្បាប់រ៉ាប់រងមិនឲ្យមានការរំលោភបំពានលើរូបរាងកាយបុគ្គលណាមួយឡើយ ។
ច្បាប់ការពារជីវិត កិត្តិយស និងសេចក្តីថ្លៃថ្នូររបស់ប្រជាពលរដ្ឋ ។ ការចោទប្រកាន់ ការចាប់ខ្លួន ការឃាត់ខ្លួន ឬការឃុំខ្លួនជនណាមួយ នឹងអាចធ្វើទៅកើត លុះត្រាតែអនុវត្តត្រឹមត្រូវតាម បញ្ញត្តិច្បាប់ ។
ការបង្ខិតបង្ខំ ការធ្វើបាបលើរូបរាងកាយ ឬប្រព្រឹត្តិកម្មណាមួយ ដែលបន្ថែមទម្ងន់ទណ្ឌកម្មអនុវត្តចំពោះជនជាប់ឃុំឃាំង ឬជាប់ពន្ធនាគារ ត្រូវហាម ឃាត់មិនឲ្យធ្វើឡើយ ។ អ្នកដៃដល់ អ្ន
ំឃាំង ឬជាប់ពន្ធនាគារ ត្រូវហាម ឃាត់មិនឲ្យធ្វើឡើយ ។ អ្នកដៃដល់ អ្នករួមប្រព្រឹត្ត និងអ្នកសមគំនិតត្រូវទទួល ទោសតាមច្បាប់ ។
ការទទួលសារភាពដែលកើតឡើងពីការបង្ខិតបង្ខំតាមផ្លូវកាយក្តី តាមផ្លូវចិត្តក្តី មិនត្រូវទុកជាភស្តុតាងនៃពិរុទ្ធភាពទេ ។
វិមតិសង្ស័យ ត្រូវបានជាប្រយោជន៍ដល់ជនជាប់ចោទ ។
ជនជាប់ចោទណាក៏ដោយ ត្រូវទុកជាមនុស្សឥតទោស ដរាបណា តុលាការមិនទាន់កាត់ទោសជាស្ថាពរ ។
ជនគ្រប់រូបមានសិទ្ធិការពារខ្លួនតាមផ្លូវតុលាការ ។

---

ប្រភព 2: ច្បាប់ស្តីពីក្រមនីតិវិធីព្រហ្មទណ្ឌ នៃព្រះរាជាណាចក្រកម្ពុជា
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 196
ដីកាបង្គាប់ឱ្យចាប់ខ្លួនអាចត្រូវបានចេញទៅលើជនត្រូវចោទ ឬបុគ្គលណាម្នាក់ដែលមានតម្រុយ ពិរុទ្ធភាព ។
ចៅក្រមស៊ើបសួរ នឹងអាចចេញដីកាបង្គាប់ឱ្យចាប់ខ្លួនបាន លុះត្រាតែ ៖
១- បទល្មើសដែលចោទប្រកាន់ ជាបទឧក្រិដ្ឋ ឬបទមជ្ឈិម ដែលត្រូវផ្តន្ទាទោសដាក់ ពន្ធនាគារ ។
២- បុគ្គលដែលពាក់ព័ន្ធ បានគេចខ្លួនមិនដឹងជាស្ថិតនៅទីកន្លែងណា ឬស្ថិតនៅក្រៅ ដែនដីនៃព្រះរាជាណាចក្រកម្ពុជា ។
ដីកាបង្គាប់ឱ្យចាប់ខ្លួន គឺជាបញ្ជា ៖

- ដល់កម្លាំងសាធារណៈ ឱ្យស្រាវជ្រាវរកចាប់ និងឱ

---

ប្រភព 3: ច្បាប់ស្តីពីក្រមនីតិវិធីព្រហ្មទណ្ឌ នៃព្រះរាជាណាចក្រកម្ពុជា
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 199
ការអនុវត្តដីកាបង្គាប់ឱ្យចាប់ខ្លួនត្រូវប្រគល់ឱ្យមន្ត្រីនគរបាលយុត្តិធម៌ ។
ក្នុងករណីបន្ទាន់ ដីកាបង្គាប់ឱ្យចាប់ខ្លួនត្រូវផ្សព្វផ្សាយទៅតាមអង្គភាពនគរបាល ឬកងរាជ អាវុធហត្ថ តាមគ្រប់មធ្យោបាយ ។ ដើមដីកាត្រូវប្រគល់នៅក្នុងរយៈពេលយ៉ាងខ្លីបំផុតដល់មន្ត្រី នគរបាលយុត្តិធម៌ ដែលទទួលបន្ទុកអនុវត្តដីកានោះ ។
មន្ត្រីនគរបាលយុត្តិធម៌ មិនអាចចូលទៅក្នុងលំនៅឋានរបស់បុគ្គលដែលពាក់ព័ន្ធមុនម៉ោង ៦ (ប្រាំមួយ) ព្រឹក និងក្រោយម៉ោង ១៨ (ដប់ប្រាំបី) ល្ងាចបាន

QUESTION: តើការផ្តល់ទីជម្រកដល់ជនដែលបានប្រព្រឹត្តបទឧក្រិដ្ឋដើម្បីគេចពីការចាប់ខ្លួនជាបទល្មើសដែរឬទេ?
Total answer pipeline: 29.50 s
Retrieval search: 0.62 s
Article selection 1: 6.10 s | prompt 6830 bytes | usage {'prompt_token_count': 2535, 'candidates_token_count': 7, 'total_token_count': 2542}
Article selection 2: 5.97 s | prompt 6916 bytes | usage {'prompt_token_count': 2528, 'candidates_token_count': 11, 'total_token_count': 2539}
LLM answer 3: 16.80 s | prompt 6629 bytes | usage {'prompt_token_count': 2249, 'candidates_token_count': 257, 'total_token_count': 2506}
Context preparation and validation: 0.01 s
ANSWER
ការផ្តល់ទីជម្រកដល់ជនដែលបានប្រព្រឹត្តបទឧក្រិដ្ឋដើម្បីគេចពីការចាប់ខ្លួន គឺជាបទល្មើស ប្រសិនបើការផ្តល់ទីជម្រកនោះ រួមបញ្ចូលទីលំនៅ ទីកន្លែងលាក់ខ្លួន មធ្យោបាយសម្រាប់ការរស់នៅ ឬគ្រប់មធ្យោបាយដែលអាចនាំឱ្យមានការងាយស្រួលក្នុងការគេចខ្លួន ឬឱ្យជននោះគេចផុតពីការស្រាវជ្រាវ។

យោង៖ មាត្រា 544 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2249, 'candidates_token_count': 257, 'total_token_count': 2506}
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
Total answer pipeline: 58.44 s
Retrieval search: 0.64 s
Article selection 1: 5.83 s | prompt 6753 bytes | usage {'prompt_token_count': 2377, 'candidates_token_count': 16, 'total_token_count': 2393}
Article selection 2: 6.48 s | prompt 6690 bytes | usage {'prompt_token_count': 2394, 'candidates_token_count': 9, 'total_token_count': 2403}
Article selection 3: 5.43 s | prompt 5096 bytes | usage {'prompt_token_count': 1801, 'candidates_token_count': 13, 'total_token_count': 1814}
LLM answer 4: 40.04 s | prompt 7045 bytes | usage {'prompt_token_count': 2231, 'candidates_token_count': 769, 'total_token_count': 3000}
Context preparation and validation: 0.02 s
ANSWER
ប្រសិនបើអ្នកធានាបានធ្វើឱ្យរលត់កាតព្វកិច្ចដោយសង ឬចេញចំណាយជំនួសកូនបំណុល អ្នកធានាត្រូវទទួលសិទ្ធិទាមទារឱ្យកូនបំណុលសងសំណងមកវិញ ប៉ុន្តែកូនបំណុលត្រូវសងត្រឹមតែកម្រិតនៃផលប្រយោជន៍ដែលខ្លួនបានទទួល ប្រសិនបើការធានាពុំមានអាណត្តិពីកូនបំណុល។ ក្នុងករណីដែលអ្នកធានាបានធានាដោយទទួលអាណត្តិពីកូនបំណុល អ្នកធានាអាចទាមទារសំណងពីកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង ប្រសិនបើអ្នកធានាបានសង ឬចេញចំណាយជំនួសកូនបំណុល។ ក្នុងករណីដែលអ្នកធានាបានរួចផុតពីកាតព្វកិច្ចដោយសងជំនួសកូនបំណុល ឬចេញចំណាយផ្សេងទៀត អ្នកធានាអាចទាមទារសំណងពីកូនបំណុល ប្រសិនបើការធានាត្រូវបានធ្វើឡើងដោយផ្ទុយពីឆន្ទៈរបស់កូនបំណុល។ អ្នកធានាដែលបានរួចផុតពីកាតព្វកិច្ចដោយសង ឬចេញចំណាយផ្សេងទៀត ត្រូវទទួលពីម្ចាស់បំណុលនូវសិទ្ធិលើបំណុលដែលជាកម្មវត្ថុនៃការធានា ហើយអាចប្រើសិទ្ធិប្រាតិភោគដែលបានធានាសិទ្ធិលើបំណុលនោះ ជំនួសម្ចាស់បំណុលបាន។

យោង៖ មាត្រា 912 និង 911 និង 913 និង 916 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2231, 'candidates_token_count': 769, 'total_token_count': 3000}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 912 (core-Civil Code-912)
ក្នុងករណីដែលការធានាពុំមានអាណត្តិពីកូនបំណុលដែលមានកាតព្វកិច្ចចម្បងទេ តែអ្នកធានានោះបានធ្វើឱ្យកូនបំណុលដែលមានកាតព្វកិច្ចចម្បងរួចផុតពីកាតព្វកិច្ចនោះ ដោយបានសងជំនួសកូនបំណុល ឬ ចេញចំណាយផេ្សងទៀតរបស់ខ្លួន កូនបំណុលនោះត្រូវសង តាមការទាមទារសំណង ត្រឹមតែកម្រិតនៃផលប្រយោជន៍ដែលខ្លួនបានទទួល ។ ប៉ុន្តែ ប្រសិនបើការធានានេះត្រូវបានធ្វើឡើងដោយផ្ទុយពីឆន្ទៈរបស់កូនបំណុលដែលមានកាតព្វកិច្ចចម្បង កូនបំណុលគ្រាន់តែត្រូវសងតាមការទាមទារសំណង ត្រឹម
- ក្រមរដ្ឋប្បវេណី, មាត្រា 911 (core-Civil Code-911)
១-ក្នុងករណីដែលអ្នកធានាបានធានាដោយទទួលអាណត្តិពីកូនបំណុលដែលមាន កាតព្វកិច្ចចម្បង ប្រសិនបើអ្នកធានាបានធ្វើឱ្យរលត់នូវកាតព្វកិច្ច ដោយបានសង ឬ បានចេញចំណាយផេ្សងទៀតរបស់ខ្លួន ជំនួសកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង នោះអ្នកធានាត្រូវទទួលសិទ្ធិទាមទារឱ្យកូនបំណុលដែលមានកាតព្វកិច្ចចម្បងសងសំណងមកខ្លួនវិញ ។
២- អ្នកធានាដែលបានកំណត់ក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ អាចទាមទារសំណង នូវចំនួនទឹកប្រាក់ដែលខ្លួនបានចេញចំណាយ និង ចំនួនការប្រាក់លើប្រាក់ចំណាយ
- ក្រមរដ្ឋប្បវេណី, មាត្រា 913 (core-Civil Code-913)
១-ក្នុងករណីដែលអ្នកធានាបានរួចផុតពីកាតព្វកិច្ចដោយបានសងជំនួសកូនបំណុល ឬ ចេញចំណាយផេ្សងទៀតរបស់ខ្លួន ដោយពុំបានឱ្យដំណឹងទៅកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង អំពីការណ៍ដែលខ្លួនបានទទួលការទាមទារពីម្ចាស់បំណុលទេ ហើយប្រសិនបើកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង មានហេតុណាមួយដែលអាចតតាំងជាមួយនឹងម្ចាស់បំណុល នោះកូនបំណុលដែលមានកាតព្វកិច្ចចម្បង អាចយកហេតុនោះទៅតតាំងនឹងការទាមទាររបស់អ្នកធានាបាន ។ ប៉ុន្តែ បើហេតុនោះជាការទូទាត់ អ្នកធានា អាចទាមទារឱ
នផ្ទាល់ទេ កូនបំណុលដែលមានកាតព្វកិច្ចចម្បងអាចចាត់ទុកថា សំណងរបស់ខ្លួន ឬ ការរួចផុតពីកាតព្វកិច្
- ក្រមរដ្ឋប្បវេណី, មាត្រា 916 (core-Civil Code-916)
១- អ្នកធានាដែលបានរួចផុតពីកាតព្វកិច្ចចម្បង ដោយបានសង ឬ ចេញចំណាយផេ្សងទៀតរបស់ខ្លួន ត្រូវទទួលពីម្ចាស់បំណុល នូវសិទ្ធិលើបំណុលដែលជាកម្មវត្ថុនៃការធានា ហើយអាចប្រើសិទ្ធិប្រាតិភោគដែលបានធានាសិទ្ធិលើបំណុលនោះ ជំនួសម្ចាស់បំណុលបាន ។
២- ក្នុងករណីដែលបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ អ្នកធានាដែលបានរួចផុតពីកាតព្វកិច្ចមួយភាគ អាចប្រើសិទ្ធិជាមួយម្ចាស់បំណុល តាមសមាមាត្រ និង ចំនួនប្រាក់ដែលខ្លួនបានរួចផុតនោះ ។ ក្នុងករណីនេះ មានតែម្ចាស់បំណុ

QUESTION: តើម្ចាស់បំណុលអាចយកវត្ថុបញ្ចាំជាកម្មសិទ្ធិរបស់ខ្លួនដោយស្វ័យប្រវត្តិនៅពេលកូនបំណុលមិនសងប្រាក់ដែរឬទេ?
Total answer pipeline: 52.70 s
Retrieval search: 0.54 s
Article selection 1: 5.64 s | prompt 6880 bytes | usage {'prompt_token_count': 2412, 'candidates_token_count': 12, 'total_token_count': 2424}
Article selection 2: 6.20 s | prompt 6895 bytes | usage {'prompt_token_count': 2452, 'candidates_token_count': 12, 'total_token_count': 2464}
Article selection 3: 5.16 s | prompt 5272 bytes | usage {'prompt_token_count': 1868, 'candidates_token_count': 11, 'total_token_count': 1879}
LLM answer 4: 35.14 s | prompt 6888 bytes | usage {'prompt_token_count': 2201, 'candidates_token_count': 590, 'total_token_count': 2791}
Context preparation and validation: 0.02 s
ANSWER
ម្ចាស់បំណុលមិនអាចយកវត្ថុបញ្ចាំជាកម្មសិទ្ធិរបស់ខ្លួនដោយស្វ័យប្រវត្តិនៅពេលកូនបំណុលមិនសងប្រាក់ទេ ប៉ុន្តែអាចទាមទារទៅតុលាការឱ្យយកវត្ថុបញ្ចាំមកសងផ្ទាល់តែម្តង លុះត្រាតែមានមូលហេតុត្រឹមត្រូវ និងត្រូវជូនដំណឹងអំពីការទាមទារនោះទៅកូនបំណុលជាមុន។ នៅពេលកូនបំណុលមិនសងបំណុល ម្ចាស់បំណុលដែលមានកិច្ចធានាអាចប្រើសិទ្ធិរបស់ខ្លួនបានដោយផ្ទាល់ចំពោះគណនី matrix ប្រសិនបើកូនបំណុលមិនសងបំណុលក្នុងគណនី ឬសិទ្ធិទទួលការបង់ប្រាក់ផ្សេងទៀត។ នៅពេលកូនបំណុលមិនសងបំណុល ម្ចាស់បំណុលមានកិច្ចធានាមានសិទ្ធិកាន់កាប់ ឬគ្រប់គ្រងទ្រព្យធានាដោយមិនចាំបាច់ប្ដឹងទៅតុលាការ បើកូនបំណុលបានយល់ព្រមប្រគល់ឱ្យដោយស្ម័គ្រចិត្តបន្ទាប់ពីកូនបំណុលមិនបានសងបំណុល matrix។

យោង៖ មាត្រា 832 នៃក្រមរដ្ឋប្បវេណី។ មាត្រា 47 និង 48 នៃច្បាប់ស្តីពីប្រតិបត្តិការដែលមានកិច្ចធានា។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2201, 'candidates_token_count': 590, 'total_token_count': 2791}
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
Total answer pipeline: 38.80 s
Retrieval search: 0.52 s
Article selection 1: 6.23 s | prompt 6873 bytes | usage {'prompt_token_count': 2501, 'candidates_token_count': 13, 'total_token_count': 2514}
Article selection 2: 7.26 s | prompt 6900 bytes | usage {'prompt_token_count': 2454, 'candidates_token_count': 15, 'total_token_count': 2469}
Article selection 3: 6.24 s | prompt 6456 bytes | usage {'prompt_token_count': 2316, 'candidates_token_count': 15, 'total_token_count': 2331}
LLM answer 4: 18.54 s | prompt 6595 bytes | usage {'prompt_token_count': 2166, 'candidates_token_count': 287, 'total_token_count': 2453}
Context preparation and validation: 0.01 s
ANSWER
ម្ចាស់បំណុលមានកាតព្វកិច្ចថែរក្សាទ្រព្យដាក់បញ្ចាំឱ្យដូចជាទ្រព្យរបស់ខ្លួន ហើយបើទ្រព្យនោះខូចខាតដោយអំពើកំហុសរបស់ខ្លួន ខ្លួនត្រូវសងតម្លៃខូចខាតនោះដោយកាត់ប្រាក់ក្នុងបំណុលបាន។ ម្ចាស់សិទ្ធិលើការបញ្ចាំត្រូវកាន់កាប់វត្ថុបញ្ចាំនោះដោយប្រុងប្រយ័ត្នក្នុងនាមជាអ្នកគ្រប់គ្រងដោយសុចរិត។

យោង៖ មាត្រា 212 នៃច្បាប់ស្តីពីភូមិបាល។ មាត្រា 823 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2166, 'candidates_token_count': 287, 'total_token_count': 2453}
SELECTED SOURCES

- ច្បាប់ស្តីពីភូមិបាល, មាត្រា 212 (1081-article-212)
ម្ចាស់បំណុលដែលបានកាន់កាប់ទ្រព្យដាក់បញ្ចាំអាចមានសិទ្ធិអាស្រ័យផលលើទ្រព្យនោះដូចជាអ្នកផលភោគដែរ លុះត្រាតែមានចែងនៅក្នុងកិច្ចសន្យាដាក់បញ្ចាំ ៖ ម្ចាស់បំណុលមានកាតព្វកិច្ចថែរក្សាទ្រព្យនោះឱ្យដូចជាទ្រព្យរបស់ខ្លួន ៖ បើទ្រព្យនោះខូចខាតដោយអំពើកំហុសណាមួយរបស់ខ្លួន ខ្លួនត្រូវសងតម្លៃខូចខាតនោះដោយកាត់ប្រាក់ក្នុងបំណុលបាន ៖
- ក្រមរដ្ឋប្បវេណី, មាត្រា 823 (core-Civil Code-823)
១-ម្ចាស់សិទ្ធិលើការបញ្ចាំ ត្រូវកាន់កាប់វត្ថុបញ្ចាំនោះដោយប្រុងប្រយ័ត្នក្នុងនាម ជាអ្នកគ្រប់គ្រងដោយសុចរិត ។
២-ប្រសិនបើម្ចាស់សិទ្ធិលើការបញ្ចាំបានធ្វើផ្ទុយនឹងបញ្ញត្តិនៃកថាខណ្ឌទី ១ ខាងលើនេះ កូនបំណុលអាចទាមទាររំលត់សិទ្ធិលើការបញ្ចាំនោះបាន ។

QUESTION: តើម្ចាស់បំណុលអាចប្រើប្រាស់វត្ថុបញ្ចាំដោយគ្មានការយល់ព្រមពីអ្នកដាក់បញ្ចាំដែរឬទេ?
Total answer pipeline: 32.06 s
Retrieval search: 0.50 s
Article selection 1: 6.86 s | prompt 7069 bytes | usage {'prompt_token_count': 2510, 'candidates_token_count': 15, 'total_token_count': 2525}
Article selection 2: 8.23 s | prompt 6712 bytes | usage {'prompt_token_count': 2425, 'candidates_token_count': 26, 'total_token_count': 2451}
LLM answer 3: 16.46 s | prompt 7012 bytes | usage {'prompt_token_count': 2314, 'candidates_token_count': 158, 'total_token_count': 2472}
Context preparation and validation: 0.01 s
ANSWER
ម្ចាស់បំណុលមិនអាចប្រើប្រាស់វត្ថុបញ្ចាំដោយគ្មានការយល់ព្រមពីអ្នកដាក់បញ្ចាំបានទេ លុះត្រាតែការប្រើប្រាស់នោះត្រឹមតែកម្រិតដែលចាំបាច់ក្នុងការរក្សាវត្ថុបញ្ចាំនោះ។

យោង៖ មាត្រា 831 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2314, 'candidates_token_count': 158, 'total_token_count': 2472}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 831 (core-Civil Code-831)
១- បើពុំមានការយល់ព្រមពីសំណាក់កូនបំណុលទេ ម្ចាស់សិទ្ធិលើការបញ្ចាំ មិនអាចប្រើប្រាស់ ឬ ជួលវត្ថុបញ្ចាំបានឡើយ ។ ប៉ុន្តែ ម្ចាស់សិទ្ធិលើការបញ្ចាំអាចប្រើប្រាស់បាន ត្រឹមតែកម្រិតដែលចាំបាច់ក្នុងការរក្សាវតុ្ថបញ្ចាំនោះ ។
២- បើម្ចាស់សិទ្ធិលើការបញ្ចាំបានប្រព្រឹត្តផ្ទុយនឹងបញ្ញត្តិនៃកថាខណ្ឌទី ១ ខាងលើនេះ កូនបំណុលអាចទាមទារឱ្យរំលត់សិទ្ធិលើការប

QUESTION: តើម្ចាស់សត្វឆ្កែត្រូវទទួលខុសត្រូវសងសំណងនៅពេលសត្វឆ្កែរបស់ខ្លួនខាំអ្នកដទៃឱ្យរងរបួសដែរឬទេ?
Total answer pipeline: 23.69 s
Retrieval search: 0.61 s
Article selection 1: 7.80 s | prompt 6958 bytes | usage {'prompt_token_count': 2576, 'candidates_token_count': 9, 'total_token_count': 2585}
Article selection 2: 6.45 s | prompt 6771 bytes | usage {'prompt_token_count': 2486, 'candidates_token_count': 9, 'total_token_count': 2495}
LLM answer 3: 8.81 s | prompt 4904 bytes | usage {'prompt_token_count': 1578, 'candidates_token_count': 104, 'total_token_count': 1682}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលដែលកាន់កាប់សត្វត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាតដែលកើតឡើងដល់អ្នកដទៃ ដោយសត្វដែលខ្លួនកាន់កាប់។

យោង៖ មាត្រា 750 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1578, 'candidates_token_count': 104, 'total_token_count': 1682}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 750 (core-Civil Code-750)
បុគ្គលដែលកាន់កាប់សត្វ ត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាតដែលកើតឡើង ដល់អ្នកដទៃ ដោយសត្វដែលខ្លួនកាន់កាប់ ។

QUESTION: តើក្រុមហ៊ុនត្រូវទទួលខុសត្រូវសងសំណងចំពោះការខូចខាតដែលបុគ្គលិកបង្កឡើងក្នុងពេលបំពេញការងារដែរឬទេ?
Total answer pipeline: 45.05 s
Retrieval search: 0.61 s
Article selection 1: 6.43 s | prompt 6748 bytes | usage {'prompt_token_count': 2353, 'candidates_token_count': 11, 'total_token_count': 2364}
Article selection 2: 7.32 s | prompt 6922 bytes | usage {'prompt_token_count': 2418, 'candidates_token_count': 15, 'total_token_count': 2433}
Article selection 3: 5.89 s | prompt 5979 bytes | usage {'prompt_token_count': 2083, 'candidates_token_count': 13, 'total_token_count': 2096}
LLM answer 4: 24.78 s | prompt 7036 bytes | usage {'prompt_token_count': 2280, 'candidates_token_count': 376, 'total_token_count': 2656}
Context preparation and validation: 0.01 s
ANSWER
បាទ/ចាស ក្រុមហ៊ុនត្រូវទទួលខុសត្រូវសងសំណងចំពោះការខូចខាតដែលបុគ្គលិកបង្កឡើងក្នុងពេលបំពេញការងារ ប្រសិនបើការខូចខាតនោះបង្កឡើងដោយខុសច្បាប់ ដោយកំហុសចេតនា ឬ ដោយកំហុសអចេតនា ក្នុងការអនុវត្តកិច្ចការ។ ក្រុមហ៊ុនត្រូវទទួលខុសត្រូវសងសំណងចំពោះការខូចខាតដែលបុគ្គលិកបង្កឡើងក្នុងពេលបំពេញការងារ ប្រសិនបើការខូចខាតនោះបង្កឡើងដោយខុសច្បាប់ ដោយកំហុសចេតនា ឬ ដោយកំហុសអចេតនា ក្នុងការអនុវត្តភារកិច្ច។

យោង៖ មាត្រា 747 និង 748 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2280, 'candidates_token_count': 376, 'total_token_count': 2656}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 747 (core-Civil Code-747)
១- បុគ្គលដែលប្រើនិយោជិតដើម្បីអនុវត្តកិច្ចការ ត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាត ដែលនិយោជិតបានបង្កដល់អ្នកដទៃដោយខុសច្បាប់ ដោយកំហុសចេតនា ឬ ដោយកំហុសអចេតនា នៅក្នុងការអនុវត្តកិច្ចការនោះ ។
២- បុគ្គលដែលស្ថិតក្នុងឋានៈត្រូវត្រួតពិនិត្យនិយោជិតជំនួសនិយោជក ត្រូវទទួលខុសត្រូវដូចគ្នានឹងនិយោជកដែរ ។ ប៉ុន្តែ បញ្ញត្តិនេះមិនត្រូវយកមកអនុវត្តឡើយ ចំពោះករណីដែលបុគ្គលនោះបានត្រួតពិនិត្យដោយត្រឹមត្រូវ ។
៣- និយោជក ឬ អ្នកត្រួតពិនិត្យជំនួស អាច
- ក្រមរដ្ឋប្បវេណី, មាត្រា 748 (core-Civil Code-748)
១- នីតិបុគ្គលត្រូវទទួលខុសត្រូវក្នុងការសងការខូចខាត ដែលសមាជិកគណៈកម្មការ នាយក ឬ អ្នកតំណាងឯទៀត បានបង្កដល់អ្នកដទៃដោយខុសច្បាប់ ដោយកំហុសចេតនា ឬ ដោយកំហុសអចេតនា ក្នុងការអនុវត្តភារកិច្ច ។
២- បើបានសងការខូចខាតតាមបញ្ញត្តិនៃកថាខណ្ឌទី ១ ខាងលើនេះ នីតិបុគ្គល អាចទាមទារសំណងពីអ្នកតំណាងដែលបានប្រព្រឹត្តអំពើបង្កការខូចខាតនោះ ។

QUESTION: តើម្ចាស់ចំណតម៉ូតូដែលគិតថ្លៃសេវាត្រូវទទួលខុសត្រូវចំពោះការបាត់បង់ម៉ូតូរបស់អតិថិជនដែរឬទេ?
Total answer pipeline: 35.36 s
Retrieval search: 0.62 s
Article selection 1: 5.98 s | prompt 6961 bytes | usage {'prompt_token_count': 2505, 'candidates_token_count': 11, 'total_token_count': 2516}
Article selection 2: 5.89 s | prompt 6770 bytes | usage {'prompt_token_count': 2409, 'candidates_token_count': 6, 'total_token_count': 2415}
LLM answer 3: 22.86 s | prompt 6690 bytes | usage {'prompt_token_count': 2171, 'candidates_token_count': 341, 'total_token_count': 2512}
Context preparation and validation: 0.01 s
ANSWER
ម្ចាស់ចំណតម៉ូតូដែលគិតថ្លៃសេវាត្រូវទទួលខុសត្រូវចំពោះការបាត់បង់ម៉ូតូរបស់អតិថិជន លើកលែងតែមានភស្តុតាងបញ្ជាក់ថា ខ្លួនមានការប្រុងប្រយ័ត្ននៅក្នុងការរក្សាម៉ូតូនោះ។ ក្នុងករណីដែលបញ្ញើត្រូវបានធ្វើឡើងតាមការទាមទាររបស់អ្នកទទួលបញ្ញើ ប្រសិនបើគ្មានការបញ្ជាក់ថាជាករណីប្រធានសក្តិទេ អ្នកទទួលបញ្ញើមិនអាចរួចផុតពីការទទួលខុសត្រូវចំពោះការធ្វើឱ្យបាត់បង់ ឬបែកបាក់បានឡើយ។

យោង៖ មាត្រា 103 នៃក្រឹត្យ-ច្បាប់ស្តីពី កិច្ចសន្យា និងការទទួលខុសត្រូវក្រៅកិច្ចសន្យា។ មាត្រា 674 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2171, 'candidates_token_count': 341, 'total_token_count': 2512}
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
Total answer pipeline: 21.73 s
Retrieval search: 0.94 s
Article selection 1: 6.46 s | prompt 6804 bytes | usage {'prompt_token_count': 2495, 'candidates_token_count': 11, 'total_token_count': 2506}
Article selection 2: 7.13 s | prompt 6566 bytes | usage {'prompt_token_count': 2326, 'candidates_token_count': 26, 'total_token_count': 2352}
LLM answer 3: 7.18 s | prompt 4456 bytes | usage {'prompt_token_count': 1435, 'candidates_token_count': 71, 'total_token_count': 1506}
Context preparation and validation: 0.01 s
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
Total answer pipeline: 15.63 s
Retrieval search: 0.88 s
Article selection 1: 7.06 s | prompt 7090 bytes | usage {'prompt_token_count': 2556, 'candidates_token_count': 22, 'total_token_count': 2578}
Article selection 2: 7.69 s | prompt 6935 bytes | usage {'prompt_token_count': 2528, 'candidates_token_count': 17, 'total_token_count': 2545}
Context preparation and validation: 0.00 s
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
{"source_ids":[1,2,3,4,5,6,9,10]}
ARTICLE SELECTION
{"source_ids":[1,2,3,4,6,9]}

QUESTION: តើអ្នកជិតខាងដែលរងផលប៉ះពាល់ពីសំឡេងរំខានមានសិទ្ធិទាមទារឱ្យបញ្ឈប់សំឡេងនោះដែរឬទេ?
Total answer pipeline: 71.31 s
Retrieval search: 0.65 s
Article selection 1: 7.87 s | prompt 6910 bytes | usage {'prompt_token_count': 2589, 'candidates_token_count': 15, 'total_token_count': 2604}
Article selection 2: 7.29 s | prompt 6996 bytes | usage {'prompt_token_count': 2548, 'candidates_token_count': 9, 'total_token_count': 2557}
Article selection 3: 6.20 s | prompt 6431 bytes | usage {'prompt_token_count': 2395, 'candidates_token_count': 11, 'total_token_count': 2406}
LLM answer 4: 49.29 s | prompt 5165 bytes | usage {'prompt_token_count': 1666, 'candidates_token_count': 864, 'total_token_count': 2530}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលមិនត្រូវធ្វើសកម្មភាពបញ្ចេញសំឡេងរំខានដែលបង្កឱ្យមានការរំខានដល់ការរស់នៅ ឬមានផលប៉ះពាល់ដល់សុខភាព ផលប្រយោជន៍សាធារណៈឬឯកជន។ កម្មសិទ្ធិករដែលមានបំណងធ្វើនៅលើដីរបស់ខ្លួន នូវអំពើដែលនឹងអាចរំខានដល់ជីវភាពរស់នៅរបស់អ្នកជិតខាង ដោយការខួងអណ្តូង ការជីកស្ទង់ ការជីករុករក ឬដោយការទុកវត្ថុមានគ្រោះថ្នាក់ វត្ថុដែលរំខានដល់អ្នកដទៃ ឬវត្ថុគ្មានអនាម័យ ត្រូវអនុលោមតាមបញ្ញតិ្តពិសេសដែលកំណត់អំពីចម្ងាយដែលត្រូវគោរព និងអំពើដែលត្រូវអនុវត្ត។ ក្នុងករណីដែលអំពើរំខានដល់ជីវភាពរស់នៅដែលមកពីឧស្ម័ន ចំហាយទឹក ក្លិន ផ្សែង ម្រែងភ្លើង កំដៅ សមេ្លង រំញ័រ ជាអាទិ៍ ដែលកើតពីដីរបស់អ្នកដទៃ ស្ថិតនៅក្នុងទំហំនៃការប្រើប្រាស់ជាធម្មតា ហើយបទដ្ឋានគតិយុត្តមិនបានហាមឃាត់ទេ កម្មសិទ្ធិករនៃដីមិនអាចទាមទារឱ្យអ្នកដទៃបញ្ឈប់នូវអំពើដែលធ្វើឱ្យមានឥទ្ធិពលដល់ដីខ្លួនបានឡើយ។ ក្នុងករណីដែលបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ កម្មសិទ្ធិករនៃដី ដែលទទួលឥទ្ធិពលអាក្រក់ដ៏ធ្ងន់ធ្ងរ តាមភាពជាក់ស្តែង អាចទាមទារឱ្យអ្នកដែលរំខានដល់ជីវភាពរស់នៅនោះសងសំណងសមរម្យបាន។

យោង៖ មាត្រា 161 នៃព្រះរាជក្រម នស/រកម/០៦២៣/០០៧ អនុម័យនៅថ្ងៃទី១៣ ខែមិថុនា ឆ្នាំ២០២៣ ស្តីពីក្រមបរិស្ថាននិងធនធានធម្មជាតិ។ មាត្រា 152 និង 140 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1666, 'candidates_token_count': 864, 'total_token_count': 2530}
SELECTED SOURCES

- ព្រះរាជក្រម នស/រកម/០៦២៣/០០៧ អនុម័យនៅថ្ងៃទី១៣ ខែមិថុនា ឆ្នាំ២០២៣ ស្តីពីក្រមបរិស្ថាននិងធនធានធម្មជាតិ, មាត្រា 161 (13453-article-161)
បុគ្គលមិនត្រូវធ្វើសកម្មភាពបញ្ចេញសំឡេង រំញ័រ ឬពន្លឺ ដែលបង្កឱ្យមានការរំខានដល់ការរស់នៅក្នុងឬ
មានផលប៉ះពាល់ដល់សុខភាព ផលប្រយោជន៍សាធារណៈឬឯកជន។
- ក្រមរដ្ឋប្បវេណី, មាត្រា 152 (core-Civil Code-152)
កម្មសិទ្ធិករដែលមានបំណងធ្វើនៅលើដីរបស់ខ្លួន នូវអំពើដែលនឹងអាចរំខានដល់ជីវភាពរស់នៅរបស់អ្នកជិតខាង ដោយការខួងអណ្តូង ការជីកស្ទង់ ការជីករុករក ឬ ដោយការទុកវត្ថុមានគ្រោះថ្នាក់ វត្ថុដែលរំខានដល់អ្នកដទៃ ឬ វត្ថុគ្មានអនាម័យ ត្រូវអនុលោមតាមបញ្ញតិ្តពិសេសដែលកំណត់អំពីចម្ងាយដែលត្រូវគោរព និង អំពើដែលត្រូវអនុវត្ត ។
- ក្រមរដ្ឋប្បវេណី, មាត្រា 140 (core-Civil Code-140)
១- ក្នុងករណីដែលអំពើរំខានដល់ជីវភាពរស់នៅដែលមកពីឧស្ម័ន ចំហាយទឹក ក្លិន ផ្សែង ម្រែងភ្លើង កំដៅ សមេ្លង រំញ័រ ជាអាទិ៍ ដែលកើតពីដីរបស់អ្នកដទៃ ស្ថិតនៅក្នុងទំហំនៃការប្រើប្រាស់ជាធម្មតា ហើយបទដ្ឋានគតិយុត្តមិនបានហាមឃាត់ទេ កម្មសិទ្ធិករនៃដីមិនអាចទាមទារឱ្យអ្នកដទៃបពា្ឈប់នូវអំពើដែលធ្វើឱ្យមានឥទ្ធិពលដល់ដីខ្លួនបានឡើយ ។
២- ក្នុងករណីដែលបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ ខាងលើនេះ កម្មសិទ្ធិករនៃដី ដែលទទួលឥទ្ធិពលអាក្រក់ដ៏ធ្ងន់ធ្ងរ តាមភាពជាក់ស្តែង អា
ទ្ធិករនៃដី ដែលទទួលឥទ្ធិពលអាក្រក់ដ៏ធ្ងន់ធ្ងរ តាមភាពជាក់ស្តែង អាចទាមទារឱ្យអ្នកដែលរំខា

QUESTION: តើសន្តតិជនអាចបោះបង់សន្តតិកម្មក្នុងរយៈពេលប៉ុន្មានខែ?
Total answer pipeline: 27.22 s
Retrieval search: 0.58 s
Article selection 1: 6.55 s | prompt 6548 bytes | usage {'prompt_token_count': 2343, 'candidates_token_count': 10, 'total_token_count': 2353}
Article selection 2: 8.11 s | prompt 6540 bytes | usage {'prompt_token_count': 2385, 'candidates_token_count': 11, 'total_token_count': 2396}
LLM answer 3: 11.97 s | prompt 6924 bytes | usage {'prompt_token_count': 2252, 'candidates_token_count': 129, 'total_token_count': 2381}
Context preparation and validation: 0.00 s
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
Total answer pipeline: 21.73 s
Retrieval search: 0.57 s
Article selection 1: 6.15 s | prompt 6883 bytes | usage {'prompt_token_count': 2516, 'candidates_token_count': 16, 'total_token_count': 2532}
Article selection 2: 7.59 s | prompt 6575 bytes | usage {'prompt_token_count': 2365, 'candidates_token_count': 16, 'total_token_count': 2381}
Article selection 3: 7.41 s | prompt 6720 bytes | usage {'prompt_token_count': 2444, 'candidates_token_count': 18, 'total_token_count': 2462}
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
{"source_ids":[1,4,8,9,10]}
ARTICLE SELECTION
{"source_ids":[1,2,5,7,10]}
ARTICLE SELECTION
{"source_ids":[1,2,3,4,5,10]}

QUESTION: តើភាគីដែលរងការខូចខាតដោយសារការផ្តាច់ការភ្ជាប់ពាក្យដោយគ្មានមូលហេតុត្រឹមត្រូវអាចទាមទារសំណងបានដែរឬទេ?
Total answer pipeline: 34.75 s
Retrieval search: 0.53 s
Article selection 1: 6.11 s | prompt 6799 bytes | usage {'prompt_token_count': 2337, 'candidates_token_count': 15, 'total_token_count': 2352}
Article selection 2: 7.95 s | prompt 6573 bytes | usage {'prompt_token_count': 2261, 'candidates_token_count': 16, 'total_token_count': 2277}
Article selection 3: 6.64 s | prompt 6523 bytes | usage {'prompt_token_count': 2257, 'candidates_token_count': 15, 'total_token_count': 2272}
LLM answer 4: 13.50 s | prompt 6813 bytes | usage {'prompt_token_count': 2173, 'candidates_token_count': 151, 'total_token_count': 2324}
Context preparation and validation: 0.01 s
ANSWER
ប្រសិនបើភាគីណាម្ខាងបដិសេធកំជាប់ពាក្យដែលបានភ្ជាប់រវាងភាគី ដោយគ្មានមូលហេតុត្រឹមត្រូវ ភាគីម្ខាងទៀតអាចទាមទារសំណងនៃការខូចខាតដែលកើតឡើងដោយសារការបដិសេធនោះបាន។

យោង៖ មាត្រា 946 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2173, 'candidates_token_count': 151, 'total_token_count': 2324}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 946 (core-Civil Code-946)
ក្នុងករណីដែលភាគីណាម្ខាងបានបដិសេធកំជាប់ពាក្យដែលបានភ្ជាប់រវាងភាគីចោល ដោយគ្មានមូលហេតុត្រឹមត្រូវ ភាគីម្ខាងទៀតអាចទាមទារសំណងនៃការខូចខាតដែលកើតឡើងដោយសារការបដិសេធចោលនោះបាន ។

QUESTION: តើការមិនបង់អាហារកាតព្វកិច្ចតាមសេចក្តីសម្រេចរបស់តុលាការជាបទល្មើសអ្វី?
Total answer pipeline: 38.29 s
Retrieval search: 0.55 s
Article selection 1: 6.51 s | prompt 6675 bytes | usage {'prompt_token_count': 2385, 'candidates_token_count': 7, 'total_token_count': 2392}
Article selection 2: 8.35 s | prompt 6906 bytes | usage {'prompt_token_count': 2489, 'candidates_token_count': 15, 'total_token_count': 2504}
Article selection 3: 5.33 s | prompt 4819 bytes | usage {'prompt_token_count': 1752, 'candidates_token_count': 11, 'total_token_count': 1763}
LLM answer 4: 17.54 s | prompt 6427 bytes | usage {'prompt_token_count': 2147, 'candidates_token_count': 204, 'total_token_count': 2351}
Context preparation and validation: 0.01 s
ANSWER
ការមិនបង់អាហារកាតព្វកិច្ចតាមសេចក្តីសម្រេចរបស់តុលាការ ដោយមិនព្រមបង់ក្នុងរយៈពេល ២ ខែយ៉ាងតិច ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ ខែទៅ ១ ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ រៀលទៅ ២.០០០.០០០ រៀល។

យោង៖ មាត្រា 324 នៃក្រមព្រហ្មទណ្ឌ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2147, 'candidates_token_count': 204, 'total_token_count': 2351}
SELECTED SOURCES

- ក្រមព្រហ្មទណ្ឌ, មាត្រា 324 (core-Criminal Code-324)
ការមិនគោរពតាមសេចក្តីសម្រេចស្ថាពររបស់តុលាការ ដោយមិនព្រមបង់ ក្នុងរយៈពេល ២ (ពីរ) ខែ យ៉ាងតិច នូវអាហារកាតព្វកិច្ចដល់សហព័ទ្ធ ឬអតីត សហព័ទ្ធរបស់ខ្លួន ដល់កូនជាអនីតិជន ដល់បច្ឆាញាតិ ឬបុព្វញាតិ ឬដល់ញាតិ ផេ្សងទៀតរបស់ខ្លួននោះ ត្រូវផ្តន្ទាទោសដាក់ពន្ធនាគារពី ១ (មួយ) ខែ ទៅ ១ (មួយ) ឆ្នាំ និងពិន័យជាប្រាក់ពី ១០០.០០០ (មួយសែន) រៀល ទៅ ២.០០០.០០០ (ពីរលាន) រៀល ។

QUESTION: តើបុគ្គលដែលចង់លែងលះដោយស្របច្បាប់ត្រូវដាក់ពាក្យសុំលែងលះទៅស្ថាប័នណា?
Total answer pipeline: 32.93 s
Retrieval search: 0.77 s
Article selection 1: 6.64 s | prompt 6960 bytes | usage {'prompt_token_count': 2531, 'candidates_token_count': 15, 'total_token_count': 2546}
Article selection 2: 8.00 s | prompt 6966 bytes | usage {'prompt_token_count': 2534, 'candidates_token_count': 11, 'total_token_count': 2545}
Article selection 3: 5.41 s | prompt 5671 bytes | usage {'prompt_token_count': 2023, 'candidates_token_count': 11, 'total_token_count': 2034}
LLM answer 4: 12.09 s | prompt 6316 bytes | usage {'prompt_token_count': 2056, 'candidates_token_count': 133, 'total_token_count': 2189}
Context preparation and validation: 0.01 s
ANSWER
បុគ្គលដែលចង់លែងលះដោយស្របច្បាប់អាចដាក់ពាក្យសុំលែងលះទៅតុលាការដែលមានសមត្ថកិច្ច ឬ ទៅក្រុមប្រឹក្សាឃុំសង្កាត់ខាងលំនៅឋាន ឬទីសំណាក់។

យោង៖ មាត្រា 982 នៃក្រមរដ្ឋប្បវេណី។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2056, 'candidates_token_count': 133, 'total_token_count': 2189}
SELECTED SOURCES

- ក្រមរដ្ឋប្បវេណី, មាត្រា 982 (core-Civil Code-982)
១- ពាក្យបណ្តឹងលែងលះគ្នា អាចដាក់ទៅតុលាការដែលមានសមត្ថកិច្ច ដោយយោងតាមបញ្ញត្តិមាត្រា ១០ (សមត្ថកិច្ចសាលាជម្រះក្តីពិសេសលើរឿងក្តីលែងលះគ្នា និង រឿងក្តីអំពីបុត្តភាព) នៃក្រមនីតិវិធីរដ្ឋប្បវេណីបាន ។
២- ភាគីអាចដាក់ពាក្យសុំលែងលះគ្នា ទៅក្រុមប្រឹក្សាឃុំសង្កាត់ ខាងលំនៅឋាន ឬ ទីសំណាក់ ដូចបានកំណត់នៅក្នុងកថាខណ្ឌទី ១ និង ទី ៣ នៃមាត្រា ១០ (សមត្ថកិច្ចសាលាជម្រះក្តីពិសេសលើរឿងក្តីលែងលះគ្នា និង រឿងក្តីអំពីបុត្តភាព) នៃក្រមនីតិវិធីរដ្ឋប្បវេណីបាន ។
ងលះគ្នា និង រឿងក្តីអំពីបុត្តភាព) នៃក្រមនីតិវិធីរដ្ឋប្បវេណីបាន ។ ក្នុងករណីនេះ

QUESTION: តើរដ្ឋធម្មនុញ្ញកម្ពុជាធានាសិទ្ធិសេរីភាពបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋដែរឬទេ?
Total answer pipeline: 54.88 s
Retrieval search: 0.76 s
Article selection 1: 6.75 s | prompt 6892 bytes | usage {'prompt_token_count': 2435, 'candidates_token_count': 11, 'total_token_count': 2446}
Article selection 2: 7.82 s | prompt 6545 bytes | usage {'prompt_token_count': 2310, 'candidates_token_count': 11, 'total_token_count': 2321}
Article selection 3: 4.91 s | prompt 4791 bytes | usage {'prompt_token_count': 1695, 'candidates_token_count': 13, 'total_token_count': 1708}
LLM answer 4: 34.62 s | prompt 6177 bytes | usage {'prompt_token_count': 2019, 'candidates_token_count': 624, 'total_token_count': 2643}
Context preparation and validation: 0.01 s
ANSWER
រដ្ឋធម្មនុញ្ញកម្ពុជាធានាសិទ្ធិសេរីភាពបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋ ដោយមានសេរីភាពខាងការបញ្ចេញមតិ សេរីភាពខាងសារពត៌មាន សេរីភាពខាងការបោះពុម្ពផ្សាយ និងសេរីភាពខាងការប្រជុំ។ ការប្រើសិទ្ធិសេរីភាពបញ្ចេញមតិត្រូវប្រព្រឹត្តតាមលក្ខខ័ណ្ឌកំណត់ក្នុងច្បាប់ និងមិនត្រូវរំលោភ ដោយប៉ះពាល់ដល់កិត្តិយសអ្នកដទៃ ទំនៀមទម្លាប់ល្អរបស់សង្គម សណ្តាប់ធ្នាប់សាធារណៈ និងសន្តិសុខជាតិ។ ច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធីក៏មានគោលបំណងធានាការការពារសេរីភាពខាងការបញ្ចេញមតិរបស់ប្រជាពលរដ្ឋតាមរយៈការធ្វើបាតុកម្មដោយសន្តិវិធីដែរ។ ច្បាប់ស្តីពីរបបសារពត៌មានក៏ធានានូវសេរីភាពសារពត៌មាន និងសេរីភាពខាងការបោះពុម្ពផ្សាយតាមរយៈមាត្រា ៣១ និងមាត្រា ៤១ នៃរដ្ឋធម្មនុញ្ញ។

យោង៖ មាត្រា 41 នៃរដ្ឋធម្មនុញ្ញ។ មាត្រា 2 នៃច្បាប់ស្តីពីការធ្វើបាតុកម្មដោយសន្តិវិធី។ មាត្រា 1 នៃច្បាប់ស្តីពីរបបសារពត៌មាន។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 2019, 'candidates_token_count': 624, 'total_token_count': 2643}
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
Total answer pipeline: 19.98 s
Retrieval search: 0.59 s
Article selection 1: 6.27 s | prompt 7007 bytes | usage {'prompt_token_count': 2483, 'candidates_token_count': 9, 'total_token_count': 2492}
Article selection 2: 6.78 s | prompt 7007 bytes | usage {'prompt_token_count': 2519, 'candidates_token_count': 6, 'total_token_count': 2525}
LLM answer 3: 6.34 s | prompt 3277 bytes | usage {'prompt_token_count': 1007, 'candidates_token_count': 79, 'total_token_count': 1086}
Context preparation and validation: 0.01 s
ANSWER
រដ្ឋធម្មនុញ្ញកំណត់ការអប់រំដោយឥតគិតថ្លៃនៅសាលារដ្ឋយ៉ាងតិច ៥ ឆ្នាំ។

យោង៖ មាត្រា 68 នៃរដ្ឋធម្មនុញ្ញ។
SUFFICIENT EVIDENCE
True
MODEL USAGE
{'prompt_token_count': 1007, 'candidates_token_count': 79, 'total_token_count': 1086}
SELECTED SOURCES

- រដ្ឋធម្មនុញ្ញ, មាត្រា 68 (core-Constitution-68)
រដ្ឋផ្តល់កិច្ចការអប់រំផ្នែកបឋម និងមធ្យមសិក្សានៅសាលារៀនសាធារណៈ សំរាប់ប្រជាពលរដ្ឋគ្រប់រូបដោយឥតបង់ថ្លៃ ។
ប្រជាពលរដ្ឋ ត្រូវបានទទួលការអប់រំយ៉ាងតិចប្រាំបួនឆ្នាំ ។
រដ្ឋជួយផ្សព្វផ្សាយនិងលើកតំកើងសាលាបាលីនិងពុទ្ធិកសិក្សា។

QUESTION: តើរដ្ឋធម្មនុញ្ញកម្ពុជាហាមឃាត់ការធ្វើទារុណកម្មលើជនជាប់ចោទដែរឬទេ?
Total answer pipeline: 36.25 s
Retrieval search: 0.62 s
Article selection 1: 7.32 s | prompt 6720 bytes | usage {'prompt_token_count': 2461, 'candidates_token_count': 14, 'total_token_count': 2475}
Article selection 2: 7.94 s | prompt 6856 bytes | usage {'prompt_token_count': 2493, 'candidates_token_count': 9, 'total_token_count': 2502}
Article selection 3: 5.34 s | prompt 5167 bytes | usage {'prompt_token_count': 1856, 'candidates_token_count': 13, 'total_token_count': 1869}
LLM answer 4: 15.02 s | prompt 7036 bytes | usage {'prompt_token_count': 2286, 'candidates_token_count': 209, 'total_token_count': 2495}
Context preparation and validation: 0.02 s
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
{"source_ids":[3,7,9,10]}
ARTICLE SELECTION
{"source_ids":[6,9]}
ARTICLE SELECTION
{"source_ids":[1,3,4,5]}
LLM ANSWER
{"claims":[{"text":"រដ្ឋធម្មនុញ្ញកម្ពុជាហាមឃាត់ការធ្វើទារុណកម្មលើជនជាប់ចោទ ព្រោះមាត្រា ៣៨ ហាមឃាត់ការបង្ខិតបង្ខំ ការធ្វើបាបលើរូបរាងកាយ ឬកម្មវិធីណាមួយដែលបន្ថែមទម្ងន់ទណ្ឌកម្មអនុវត្តចំពោះជនជាប់ឃុំឃាំង ឬជាប់ពន្ធនាគារ។","source_id":4}]}}
RETRIEVED CONTEXT
ប្រភព 1: ច្បាប់ស្តីពីពន្ធនាគារ
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 25
រាល់ការធ្វើទារុណកម្ម ទណ្ឌកម្មអមនុស្សធម៌ ឬការប្រើប្រាស់ឧបករណ៍ផ្សេងៗ ដើម្បីដាក់ទោសទណ្ឌដល់ជនជាប់ឃុំ ត្រូវហាមឃាត់ លើកលែងតែខ្នោះដៃដែលត្រូវបានអនុញ្ញាតតាមមាត្រា ៥០ នៃច្បាប់នេះ ៕

---

ប្រភព 2: ច្បាប់ស្តីពីយុត្តិធម៌អនីតិជន
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 23
មន្ត្រីនគរបាលយុត្តិធម៌មិនត្រូវយកអនីតិជនទៅដាក់បង្ហាញមុខជាសាធារណៈឡើយ ក្នុងករណីគ្មានការយល់ព្រមជាមុនពីអនីតិជន ដោយមានការពិគ្រោះយោបល់ជាមួយមេធាវី អ្នកតំណាងដែលច្បាប់បានកំណត់ ឬអ្នកទទួលខុសត្រូវបុព្វជ្ជាបណ្តោះអាសន្នរបស់អនីតិជន ។ ក្នុងករណីអនីតិជនយល់ព្រម ត្រូវមានកំណត់ហេតុជាលាយលក្ខណ៍អក្សរ និងផ្តិតស្នាមមេដៃ ។
អនីតិជនដែលត្រូវបានឃាត់ខ្លួន ត្រូវដាក់ដាច់ដោយឡែកពីមនុស្សធំ និងទៅតាមភេទ ។
អនីតិជនមិនត្រូវទទួលបានទារុណកម្ម ការធ្វើទារ
ស្សធំ និងទៅតាមភេទ ។
អនីតិជនមិនត្រូវទទួលបានទារុណកម្ម ការធ្វើទារុណកម្ម ការគំរាមកំហែង ការសម្ពាធកំភ័យ ឬធ្វើណាមួយផ្សេងទៀតដែលនាំឲ្យប៉ះពាល់ដល់សេចក្តីថ្លៃថ្នូររបស់អនីតិជន ឬទទួលរងអំពើហិង្សាណាមួយឡើយ ។
វិធានដែលបានបញ្ញត្តិនៅក្នុងមាត្រានេះ មានលក្ខណៈដាច់ខាតត្រូវតែគោរពតាម បើមិនដូជ្នោះទេ នឹងនាំឲ្យមានមោឃភាពនៃនីតិវិធី ។

---

ប្រភព 3: ច្បាប់ស្តីពីយុត្តិធម៌អនីតិជន
កាលបរិច្ឆេទ៖ 2024
មាត្រា: 80
អនីតិជនដែលជាប់ឃុំទាំងឡាយត្រូវទទួលបានសិទ្ធិជាមូលដ្ឋានដូចតទៅ ៖

- សិទ្ធិទទួលបានការសិក្សាអប់រំ
- សិទ្ធិរួចផុតពីការធ្វើទារុណកម្ម អំពើឃោរឃៅ អមនុស្សធម៌ បន្ទាបបន្តោស ការដាក់ទណ្ឌកម្មលើរាងកាយ និងផ្លូវចិត្ត ឬគ្រប់ទម្រង់ផ្សេងទៀតនៃការធ្វើទារុណកម្មរួមមានការដាក់ឱ្យនៅឯកោ ការដាក់កំហិត ឬដកហូតសិទ្ធិទាក់ទងជាមួយគ្រួសារ ការកាត់បន្ថយរបបអាហារ និងពលកម្មដោយបង្ខំ
- សិទ្ធិទទួលបានការធានាថែរក្សាវិន័យដែលស្របតាមសេចក្តីថ្លៃថ្នូររបស់អនីតិជន
- សិ

---

ប្រភព 4: រដ្ឋធម្មនុញ្ញ
មាត្រា: 38
ច្បាប់រ៉ាប់រងមិនឲ្យមានការរំលោភបំពានលើរូបរាងកាយបុគ្គលណាមួយឡើយ ។
ច្បាប់ការពារជីវិត កិត្តិយស និងសេចក្តីថ្លៃថ្នូររបស់ប្រជាពលរដ្ឋ ។ ការចោទប្រកាន់ ការចាប់ខ្លួន ការឃាត់ខ្លួន ឬការឃុំខ្លួនជនណាមួយ នឹងអាចធ្វើទៅកើត លុះត្រាតែអនុវត្តត្រឹមត្រូវតាម បញ្ញត្តិច្បាប់ ។
ការបង្ខិតបង្ខំ ការធ្វើបាបលើរូបរាងកាយ ឬប្រព្រឹត្តិកម្មណាមួយ ដែលបន្ថែមទម្ងន់ទណ្ឌកម្មអនុវត្តចំពោះជនជាប់ឃុំឃាំង ឬជាប់ពន្ធនាគារ ត្រូវហាម ឃាត់មិនឲ្យធ្វើឡើយ ។ អ្នកដៃដល់ អ្ន
