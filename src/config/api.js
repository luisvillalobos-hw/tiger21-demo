// API Configuration for different environments

const getApiConfig = () => {
  // Check if we're running in Docker (production build served by nginx)
  const isDockerEnvironment = window.location.hostname !== 'localhost';

  if (isDockerEnvironment) {
    // In Docker, frontend and backend are in the same network
    // Frontend runs on port 3000, backend on port 8000
    return {
      baseURL: `http://${window.location.hostname}:8000`,
      socketURL: `http://${window.location.hostname}:8000`
    };
  } else {
    // Local development
    return {
      baseURL: 'http://localhost:8000',
      socketURL: 'http://localhost:8000'
    };
  }
};

export const apiConfig = getApiConfig();

export default apiConfig;