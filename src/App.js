import React, { useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { Box } from '@mui/material';
import DeepResearchInterface from './components/DeepResearchInterface';
import Sidebar from './components/Sidebar';
import './App.css';

const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#10a37f',
    },
    secondary: {
      main: '#dc004e',
    },
    background: {
      default: '#ffffff',
      paper: '#ffffff',
    },
    text: {
      primary: '#000000',
      secondary: '#6b7280',
    },
  },
  typography: {
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    h3: {
      fontWeight: 600,
    },
    h4: {
      fontWeight: 500,
    },
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          border: 'none',
        },
      },
    },
  },
});

function App() {
  const [conversations, setConversations] = useState([
    {
      id: '1',
      title: 'Multifamily Value-Add Properties NYC',
      updatedAt: new Date().toISOString(),
      messages: []
    },
    {
      id: '2',
      title: 'Distressed Properties Analysis',
      updatedAt: new Date(Date.now() - 86400000).toISOString(), // Yesterday
      messages: []
    },
    {
      id: '3',
      title: 'Texas Market Opportunities',
      updatedAt: new Date(Date.now() - 172800000).toISOString(), // 2 days ago
      messages: []
    },
  ]);

  const [activeConversationId, setActiveConversationId] = useState(conversations[0]?.id);

  const handleNewConversation = () => {
    const newConversation = {
      id: Date.now().toString(),
      title: 'New Chat',
      updatedAt: new Date().toISOString(),
      messages: []
    };
    setConversations(prev => [newConversation, ...prev]);
    setActiveConversationId(newConversation.id);
  };

  const handleSelectConversation = (conversationId) => {
    setActiveConversationId(conversationId);
  };

  const updateConversationTitle = (conversationId, newTitle) => {
    setConversations(prev =>
      prev.map(conv =>
        conv.id === conversationId
          ? { ...conv, title: newTitle, updatedAt: new Date().toISOString() }
          : conv
      )
    );
  };

  const activeConversation = conversations.find(conv => conv.id === activeConversationId);

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ display: 'flex', height: '100vh' }}>
        <Sidebar
          conversations={conversations}
          activeConversationId={activeConversationId}
          onSelectConversation={handleSelectConversation}
          onNewConversation={handleNewConversation}
        />

        <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <DeepResearchInterface
            conversationId={activeConversationId}
            onUpdateTitle={updateConversationTitle}
          />
        </Box>
      </Box>
    </ThemeProvider>
  );
}

export default App;