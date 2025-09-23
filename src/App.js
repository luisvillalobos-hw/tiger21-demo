import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Container, AppBar, Toolbar, Typography, Box } from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import SearchInterface from './components/SearchInterface';
import ChatInterface from './components/ChatInterface';
import './App.css';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#f5f5f5',
    },
  },
  typography: {
    h3: {
      fontWeight: 600,
    },
    h4: {
      fontWeight: 500,
    },
  },
});

function App() {
  const [searchQueryFromChat, setSearchQueryFromChat] = useState('');

  const handleChatSearchQuery = (query) => {
    // This will be passed to SearchInterface to trigger a search
    setSearchQueryFromChat(query);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static" elevation={1}>
        <Toolbar>
          <SearchIcon sx={{ mr: 2 }} />
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Tiger21 Deal Sourcing Platform
          </Typography>
          <Typography variant="subtitle2" sx={{ opacity: 0.8 }}>
            ADK Multi-Agent Search
          </Typography>
        </Toolbar>
      </AppBar>

      <Container maxWidth="xl" sx={{ mt: 4, mb: 4, pr: { lg: 6 } }}>
        <Box sx={{ mb: 4 }}>
          <Typography variant="h4" component="h1" gutterBottom>
            Investment Opportunity Discovery
          </Typography>
          <Typography variant="subtitle1" color="text.secondary">
            Powered by specialized AI agents for real estate, financial, and government data sources
          </Typography>
        </Box>

        <SearchInterface searchQueryFromChat={searchQueryFromChat} />
      </Container>

      {/* Chat Interface - Always rendered, controls its own visibility */}
      <ChatInterface onSearchQuery={handleChatSearchQuery} />
    </ThemeProvider>
  );
}

export default App;
