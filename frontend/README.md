# Steam Reviews Classification – Frontend

This is the frontend application for the Steam Reviews Classification project.

## Technologies

- React
- Vite
- JavaScript
- CSS

## Requirements

- Node.js
- npm

## Installation

From the `frontend` directory, install the dependencies:

```bash
npm install
```

## Run the application

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

http://localhost:5173

## Backend connection

The frontend communicates with the FastAPI backend through:

`http://127.0.0.1:8000/predict`

Make sure the backend is running before analyzing reviews.

## Features

- Submit Steam reviews for classification.
- Display the predicted recommendation label.
- Handle empty input and API errors.
- Display the prediction result through a responsive interface.