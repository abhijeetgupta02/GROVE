# Literature for the revision

These studies cover construction inspection, affirmative-answer scoring, confidence estimation, and operating thresholds. The arXiv entries cite the version checked.

- **Are large pre-trained vision language models effective construction safety inspectors**. Data-Centric Engineering, 2026. The source benchmark reports separate precision and recall for four rules and evaluates explanations and boxes under a staged protocol. Its Table 7 supplies context for excess alerts. [Paper](https://doi.org/10.1017/dce.2026.10044)

- **Using Vision Language Models for Safety Hazard Identification in Construction**. arXiv:2504.09083, 2025. Guideline-based prompts on 1,100 site images are a direct construction comparator. Their semantic text evaluation answers a different question from a thresholded category decision. [Paper](https://arxiv.org/abs/2504.09083)

- **Integration of Object Detection and Small VLMs for Construction Safety Hazard Identification**. arXiv:2604.05210, 2026. The detector provides object locations to the reasoning model before it judges hazards. In GROVE the detector acts after the category decision, so the two grounding architectures make different claims. [Paper](https://arxiv.org/abs/2604.05210)

- **Toward trustworthy construction safety hazard detection with visual-language models**. Journal of Information Technology in Construction, 2026. Examines visually unsupported hazard claims and retrieval-based mitigation. This motivates counting false alarms and inspecting their causes. [Paper](https://www.itcon.org/paper/2026/45)

- **Evaluating Text-to-Visual Generation with Image-to-Text Generation**. European Conference on Computer Vision, 2024. VQAScore uses the probability of an affirmative visual answer. C1 adapts this idea to a target-calibrated hazard decision and normalizes the observed yes and no token mass. [Paper](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/1435_ECCV_2024_paper.php)

- **GenAI-Bench: Evaluating and Improving Compositional Text-to-Visual Generation**. arXiv:2406.13743, 2024. Tests VQAScore against human alignment ratings on compositional text. Ranking agreement in that task supplies precedent for scoring, while GROVE needs category-specific decisions under label shift. [Paper](https://arxiv.org/abs/2406.13743)

- **Calibration-Tuning: Teaching Large Language Models to Know What They Don’t Know**. First Workshop on Uncertainty-Aware NLP, 2024. Studies confidence in answer correctness and the difficulty of assigning probability to multiple equivalent phrasings. Threshold selection alone does not show that a hazard score is calibrated as a probability. [Paper](https://aclanthology.org/2024.uncertainlp-1.1/)

- **Seeing is Believing, but How Much? A Comprehensive Analysis of Verbalized Calibration in Vision-Language Models**. Empirical Methods in Natural Language Processing, 2025. Measures verbalized confidence across multimodal tasks. Supports evaluating the actual distribution of confidence answers alongside next-token scores. [Paper](https://aclanthology.org/2025.emnlp-main.74/)

- **VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning**. Annual Meeting of the Association for Computational Linguistics, 2026. Treats perceptual and reasoning confidence separately. Its distinction is relevant when a correct category decision accompanies a misplaced evidence box. [Paper](https://aclanthology.org/2026.acl-long.2074/)

- **Cost-Aware Calibration of Classifiers**. INFORMS Journal on Data Science (online publication), 2024. Formulates asymmetric costs of probability miscalibration. It helps distinguish calibrating probabilities, selecting a threshold for F1, and assigning costs to inspector alerts. [Paper](https://doi.org/10.1287/ijds.2024.0038)

- **Navigating prevalence shifts in image analysis algorithm deployment**. Medical Image Analysis, 2025. Tests how prevalence shift affects calibration, threshold choice and evaluation across medical imaging tasks. It motivates reporting expected alert burden and recall under a stated target prevalence. [Paper](https://www.sciencedirect.com/science/article/pii/S1361841525000520)

## BibTeX

```bibtex
@article{ChenZou2026,
  author = {Xuezheng Chen and Zhengbo Zou},
  title = {{Are large pre-trained vision language models effective construction safety inspectors}},
  journal = {Data-Centric Engineering},
  year = {2026},
  url = {https://doi.org/10.1017/dce.2026.10044}
}

@article{Adil2025,
  author = {Muhammad Adil and Gaang Lee and Vicente A. Gonzalez and Qipei Mei},
  title = {{Using Vision Language Models for Safety Hazard Identification in Construction}},
  journal = {arXiv:2504.09083},
  year = {2025},
  url = {https://arxiv.org/abs/2504.09083}
}

@article{Adil2026,
  author = {Muhammad Adil and Mehmood Ahmed and Muhammad Aqib and Vicente A. Gonzalez and Gaang Lee and Qipei Mei},
  title = {{Integration of Object Detection and Small VLMs for Construction Safety Hazard Identification}},
  journal = {arXiv:2604.05210},
  year = {2026},
  url = {https://arxiv.org/abs/2604.05210}
}

@article{Orooje2026,
  author = {M. S. Orooje and F. Re Cecconi and G. Lee and Q. Mei and M. Adil},
  title = {{Toward trustworthy construction safety hazard detection with visual-language models}},
  journal = {Journal of Information Technology in Construction},
  year = {2026},
  url = {https://www.itcon.org/paper/2026/45}
}

@inproceedings{Lin2024,
  author = {Zhiqiu Lin and Deepak Pathak and Baiqi Li and Jiayao Li and Xide Xia and Graham Neubig and Pengchuan Zhang and Deva Ramanan},
  title = {{Evaluating Text-to-Visual Generation with Image-to-Text Generation}},
  booktitle = {European Conference on Computer Vision},
  year = {2024},
  url = {https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/1435_ECCV_2024_paper.php}
}

@article{Li2024GenAI,
  author = {Baiqi Li and Zhiqiu Lin and Deepak Pathak and Jiayao Li and Yixin Fei and Kewen Wu and Tiffany Ling and Xide Xia and Pengchuan Zhang and Graham Neubig and Deva Ramanan},
  title = {{GenAI-Bench: Evaluating and Improving Compositional Text-to-Visual Generation}},
  journal = {arXiv:2406.13743},
  year = {2024},
  url = {https://arxiv.org/abs/2406.13743}
}

@inproceedings{Kapoor2024,
  author = {Sanyam Kapoor and Nate Gruver and Manley Roberts and Arka Pal and Samuel Dooley and Micah Goldblum and Andrew Wilson},
  title = {{Calibration-Tuning: Teaching Large Language Models to Know What They Don’t Know}},
  booktitle = {First Workshop on Uncertainty-Aware NLP},
  year = {2024},
  url = {https://aclanthology.org/2024.uncertainlp-1.1/}
}

@inproceedings{Xuan2025,
  author = {Weihao Xuan and Qingcheng Zeng and Heli Qi and Junjue Wang and Naoto Yokoya},
  title = {{Seeing is Believing, but How Much? A Comprehensive Analysis of Verbalized Calibration in Vision-Language Models}},
  booktitle = {Empirical Methods in Natural Language Processing},
  year = {2025},
  url = {https://aclanthology.org/2025.emnlp-main.74/}
}

@inproceedings{Xiao2026,
  author = {Wenyi Xiao and Xinchi Xu and Leilei Gan},
  title = {{VL-Calibration: Decoupled Confidence Calibration for Large Vision-Language Models Reasoning}},
  booktitle = {Annual Meeting of the Association for Computational Linguistics},
  year = {2026},
  url = {https://aclanthology.org/2026.acl-long.2074/}
}

@article{YangBi2024,
  author = {Mochen Yang and Xuan Bi},
  title = {{Cost-Aware Calibration of Classifiers}},
  journal = {INFORMS Journal on Data Science (online publication)},
  year = {2024},
  url = {https://doi.org/10.1287/ijds.2024.0038}
}

@article{Godau2025,
  author = {Patrick Godau and Piotr Kalinowski and Evangelia Christodoulou and Annika Reinke and Minu Tizabi and Luciana Ferrer and Paul Jäger and Lena Maier-Hein},
  title = {{Navigating prevalence shifts in image analysis algorithm deployment}},
  journal = {Medical Image Analysis},
  year = {2025},
  url = {https://www.sciencedirect.com/science/article/pii/S1361841525000520}
}
```

