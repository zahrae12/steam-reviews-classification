# Application Testing Report

## 1. Overview

The purpose of this testing phase was to verify the functionality, integration, input validation, and response performance of the Steam Reviews Classification application.

The application consists of a React frontend, a FastAPI backend, and a trained NLP classification pipeline.

## 2. Functional Testing

Five different textual inputs were submitted to the prediction API.

| Test input | Predicted result | HTTP status |
|---|---|---|
| This game is amazing! I love the gameplay. | Recommended | 200 OK |
| This game is terrible, boring and full of bugs. | Not Recommended | 200 OK |
| The graphics are beautiful but the gameplay is disappointing. | Recommended | 200 OK |
| I really enjoyed playing this game. | Recommended | 200 OK |
| I cannot recommend this game. | Recommended | 200 OK |

All five requests were successfully processed by the API.

The results demonstrate that the application can handle different review types. However, the final example reveals a limitation in handling negation.

## 3. Input Validation

Invalid input handling was tested through the API and frontend.

| Test case | Expected behavior | Result |
|---|---|---|
| Empty review | Reject input | Passed |
| Whitespace-only review | Reject input | Passed |
| Empty frontend submission | Prevent submission | Passed |

The API returns HTTP 400 for empty or whitespace-only reviews.

## 4. Frontend and Backend Integration

The React frontend was tested with the FastAPI backend running locally.

The following behaviors were verified:

- Submission of positive reviews.
- Submission of negative reviews.
- Display of classification results.
- Handling of empty input.
- Communication between the frontend and backend.

The complete prediction pipeline was successfully tested.

## 5. API Performance Testing

Five sequential API requests were executed locally using PowerShell's `Measure-Command`.

| Request | Response time |
|---|---:|
| 1 | 14.56 ms |
| 2 | 6.72 ms |
| 3 | 7.59 ms |
| 4 | 7.52 ms |
| 5 | 10.03 ms |

**Performance summary:**

- Average response time: 9.28 ms
- Median response time: 7.59 ms
- Minimum response time: 6.72 ms
- Maximum response time: 14.56 ms
- Successful requests: 5/5

These measurements represent local sequential API requests, including HTTP communication overhead. They are not a formal load or concurrency benchmark.

## 6. Identified Limitations

Testing revealed that the model can struggle with:

- Negation and recommendation-related expressions.
- Mixed positive and negative opinions.
- Ambiguous or context-dependent reviews.

For example, the sentence "I cannot recommend this game" was classified as Recommended.

These limitations are consistent with the error analysis conducted during model evaluation.

## 7. Conclusion

The application successfully integrates the trained NLP model with a FastAPI backend and React frontend.

Functional tests confirmed that the prediction endpoint processes valid reviews and rejects invalid inputs. Local performance measurements also demonstrated fast response times.

The application is functional in its local development environment. Further testing under concurrent requests and deployment in a production environment would be necessary to assess production performance.