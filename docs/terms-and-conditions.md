# Terms and Conditions

**CV Studio — Usage Policy**

Last updated: December 2024
Maintained by [@Santhosh-p653](https://github.com/Santhosh-p653)

---

## 1. What CV Studio Is

CV Studio is an open-source, educational application for demonstrating Computer Vision operations using OpenCV and Streamlit. It is provided free of charge for personal learning, classroom use, and developer exploration.

It is not a commercial product. It carries no SLA, no uptime guarantee, and no data processing agreement. It is a teaching tool.

---

## 2. What You Can Do

**You may:**

- Use CV Studio for personal learning and experimentation
- Use it in a classroom, workshop, or educational session
- Fork the repository and modify it for your own projects
- Deploy your own instance of CV Studio on any cloud provider
- Share the application URL with participants in a session you are running
- Reference CV Studio in a blog post, talk, or portfolio, with attribution to the original repository
- Contribute improvements, bug fixes, or new pages via pull request
- Use the documentation and case studies for educational purposes, with attribution

---

## 3. What You Must Not Do

**You must not:**

- Upload images that contain content that is illegal under any applicable law
- Upload images of other people without their knowledge and consent
- Attempt to extract, intercept, or store image data processed by a shared deployment of CV Studio
- Use CV Studio to process images for surveillance, monitoring, profiling, or tracking of individuals without their explicit consent
- Use CV Studio in any context that requires compliance with GDPR, HIPAA, CCPA, or similar data protection regulations — it is not certified for these use cases
- Intentionally upload malformed files designed to cause errors, crashes, or security vulnerabilities (fuzzing, DoS)
- Attempt to access or modify another user's session data
- Remove or obscure the attribution to [@Santhosh-p653](https://github.com/Santhosh-p653) when redistributing or publishing derived work
- Use the CV Studio name or branding for a commercial product without written permission
- Deploy CV Studio in a production environment where real user data, medical images, legal documents, or other sensitive content will be processed — it is not built or audited for that purpose

---

## 4. Image and Webcam Data

This section explains exactly what happens to your images.

**What we do:**
- Uploaded images and webcam snapshots are saved to a temporary directory (`/tmp`) inside the running container
- Each file is given a randomly generated name with no connection to your identity
- The file is read by OpenCV, processed, and the result is sent back to your browser
- A cleanup timer deletes the file 20 minutes after it was first processed
- If the container restarts for any reason, all files in `/tmp` are deleted immediately

**What we do not do:**
- We do not store images in any database or persistent storage
- We do not upload images to S3, cloud storage, or any external service
- We do not log image filenames, content, or metadata beyond what Streamlit's default request logging captures
- We do not share, sell, or use images for training any model

**Your responsibility:**
Do not upload images that you would not want stored temporarily on a server you do not control. The 20-minute TTL and in-container ephemeral storage provide reasonable privacy for educational use. They are not a substitute for proper data handling in regulated environments.

---

## 5. Webcam Access

CV Studio requests access to your camera when you use pages that support webcam input. This access is:

- Requested through your browser's standard camera permission prompt
- Used only to capture a still frame when you explicitly click the capture button
- Not used for continuous recording or streaming to any server
- Governed entirely by your browser's permission system — you can revoke it at any time

CV Studio does not have access to your webcam outside of the browser session. No video is stored or transmitted beyond the single frame you choose to capture.

---

## 6. Open Source License

CV Studio is released under the MIT License. See [LICENSE.md](../LICENSE.md) for the full text.

The MIT License means:
- You may use, copy, modify, and distribute this software for any purpose, including commercial purposes
- You must include the original copyright notice and the MIT License text in any substantial copy or distribution
- The software is provided "as is" with no warranty of any kind

---

## 7. No Warranty

CV Studio is provided without warranty of any kind, express or implied. This includes but is not limited to:

- No warranty that it will be available at any given time
- No warranty that it will produce correct results for any particular image
- No warranty that it is free from security vulnerabilities
- No warranty that it is suitable for any particular purpose

Use it knowing this. If you find a bug or security issue, please report it via a [GitHub issue](https://github.com/Santhosh-p653/cv-cloud-aws/issues).

---

## 8. Acceptable Use in Workshop Settings

If you are running a workshop or session using CV Studio:

- Remind participants not to upload images of other people without consent
- Do not connect the app to a production database or storage layer without first conducting a security review
- Do not collect participant-uploaded images for any purpose
- If you are recording the session, inform participants before anyone shares their screen or uploads an image

---

## 9. Contributions

By submitting a pull request or issue to this repository, you agree that your contribution will be licensed under the same MIT License as the project. You confirm that you have the right to submit the code or content you are contributing.

---

## 10. Changes to These Terms

These terms may be updated when the project scope changes significantly. The date at the top of this document reflects the most recent revision. Continued use of the application after a revision constitutes acceptance of the updated terms.

---

## 11. Contact

For questions about these terms, appropriate use cases, or anything not covered here:

- Open a [GitHub Discussion](https://github.com/Santhosh-p653/cv-cloud-aws/discussions)
- File a [GitHub Issue](https://github.com/Santhosh-p653/cv-cloud-aws/issues)
- Reach the maintainer via GitHub at [@Santhosh-p653](https://github.com/Santhosh-p653)
