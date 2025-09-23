import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Paper,
  IconButton,
  Typography,
  TextField,
  Avatar,
  Chip,
  Tooltip,
  Divider,
  CircularProgress,
  Fade,
  Zoom,
  List,
  ListItem,
  ListItemText,
  Drawer,
  useTheme,
  useMediaQuery
} from '@mui/material';
import {
  Send as SendIcon,
  Close as CloseIcon,
  Chat as ChatIcon,
  SmartToy as BotIcon,
  Person as PersonIcon,
  AttachFile as AttachFileIcon,
  Mic as MicIcon,
  ContentCopy as CopyIcon,
  ExpandMore as ExpandIcon,
  ExpandLess as CollapseIcon,
  Refresh as RefreshIcon,
  Psychology as AiIcon
} from '@mui/icons-material';
import ReactMarkdown from 'react-markdown';
import { format } from 'date-fns';

const ChatInterface = ({ onSearchQuery }) => {
  const theme = useTheme();
  const isMobile = useMediaQuery(theme.breakpoints.down('sm'));
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'bot',
      content: "Hello! I'm your AI investment assistant. I can help you search for investment opportunities across real estate, financial markets, and government programs. How can I assist you today?",
      timestamp: new Date(),
      agent: 'assistant'
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [selectedAgent, setSelectedAgent] = useState('auto');
  const [chatWidth, setChatWidth] = useState(400);
  const [isDragging, setIsDragging] = useState(false);

  const suggestedPrompts = [
    "Find multifamily properties in Los Angeles",
    "Show me LIHTC opportunities in Texas",
    "What government housing programs are available?",
    "Search for industrial real estate deals in Chicago",
    "Find recent M&A activity in real estate sector"
  ];

  const agents = [
    { id: 'auto', name: 'Auto Select', description: 'Let AI choose the best agent' },
    { id: 'orchestrator', name: 'Orchestrator', description: 'Coordinates all agents' },
    { id: 'real_estate', name: 'Real Estate', description: 'Property listings and markets' },
    { id: 'financial', name: 'Financial/News', description: 'M&A and financial data' },
    { id: 'government', name: 'Government', description: 'HUD and LIHTC programs' },
    { id: 'synthesis', name: 'Synthesis', description: 'Analysis and insights' }
  ];

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputMessage,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsTyping(true);

    // Check if this is a search query
    const searchKeywords = ['find', 'search', 'show', 'look for', 'get', 'list'];
    const isSearchQuery = searchKeywords.some(keyword =>
      inputMessage.toLowerCase().includes(keyword)
    );

    if (isSearchQuery && onSearchQuery) {
      // Extract search query and trigger search
      const searchQuery = inputMessage
        .replace(/^(find|search|show me|look for|get|list)\s*/i, '')
        .trim();

      // Simulate AI response
      setTimeout(() => {
        const botMessage = {
          id: Date.now(),
          type: 'bot',
          content: `I'll search for "${searchQuery}" across all our data sources. Starting the multi-agent search now...`,
          timestamp: new Date(),
          agent: 'orchestrator'
        };
        setMessages(prev => [...prev, botMessage]);
        setIsTyping(false);

        // Trigger the actual search
        onSearchQuery(searchQuery);

        // Add follow-up message
        setTimeout(() => {
          const followUpMessage = {
            id: Date.now() + 1,
            type: 'bot',
            content: "The search is now running. You can see the agent progress in the main panel. Feel free to ask me any questions about the results or request a different search.",
            timestamp: new Date(),
            agent: 'assistant'
          };
          setMessages(prev => [...prev, followUpMessage]);
        }, 2000);
      }, 1000);
    } else {
      // Simulate regular chat response
      setTimeout(() => {
        const botMessage = {
          id: Date.now(),
          type: 'bot',
          content: generateAIResponse(inputMessage, selectedAgent),
          timestamp: new Date(),
          agent: selectedAgent === 'auto' ? 'assistant' : selectedAgent
        };
        setMessages(prev => [...prev, botMessage]);
        setIsTyping(false);
      }, 1500);
    }
  };

  const generateAIResponse = (query, agent) => {
    // Simulate intelligent responses based on query
    const lowerQuery = query.toLowerCase();

    if (lowerQuery.includes('help')) {
      return "I can help you with:\n\n• **Property Search**: Find real estate investment opportunities\n• **Financial Analysis**: M&A deals and market trends\n• **Government Programs**: HUD, LIHTC, and affordable housing\n• **Market Insights**: Cross-reference data from multiple sources\n\nJust describe what you're looking for, and I'll coordinate the right agents to help you.";
    } else if (lowerQuery.includes('how') && lowerQuery.includes('work')) {
      return "I coordinate a team of specialized AI agents:\n\n1. **Orchestrator Agent** plans and distributes tasks\n2. **Real Estate Agent** searches property databases\n3. **Financial Agent** analyzes market and M&A data\n4. **Government Agent** finds federal/state programs\n5. **Synthesis Agent** combines and validates all findings\n\nTogether, we provide comprehensive investment intelligence.";
    } else if (lowerQuery.includes('report')) {
      return "Once we find opportunities, you can generate a detailed PDF report that includes:\n\n• Executive summary\n• Detailed opportunity listings\n• Market analysis with charts\n• Agent performance metrics\n• Investment grade ratings\n\nJust click the 'Generate PDF Report' button after a search completes.";
    } else {
      return `I understand you're interested in: "${query}"\n\nTo get started, try asking me to search for specific investment opportunities. For example:\n• "Find multifamily properties in California"\n• "Search for LIHTC opportunities"\n• "Show me recent real estate M&A deals"\n\nWould you like me to search for something specific?`;
    }
  };

  const handlePromptClick = (prompt) => {
    setInputMessage(prompt);
    inputRef.current?.focus();
  };

  const handleCopyMessage = (content) => {
    navigator.clipboard.writeText(content);
  };

  const handleNewChat = () => {
    setMessages([{
      id: Date.now(),
      type: 'bot',
      content: "New chat started. How can I help you find investment opportunities today?",
      timestamp: new Date(),
      agent: 'assistant'
    }]);
  };

  const handleMouseDown = (e) => {
    setIsDragging(true);
    e.preventDefault();
  };

  const handleMouseMove = (e) => {
    if (isDragging) {
      const newWidth = window.innerWidth - e.clientX;
      if (newWidth >= 320 && newWidth <= 600) {
        setChatWidth(newWidth);
      }
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  useEffect(() => {
    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      return () => {
        document.removeEventListener('mousemove', handleMouseMove);
        document.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isDragging]);

  return (
    <>
      {/* Chat Toggle Button */}
      <Zoom in={!isOpen}>
        <Tooltip title="Open AI Assistant">
          <IconButton
            onClick={() => setIsOpen(true)}
            sx={{
              position: 'fixed',
              right: 20,
              bottom: 20,
              bgcolor: 'primary.main',
              color: 'white',
              width: 60,
              height: 60,
              boxShadow: 4,
              '&:hover': {
                bgcolor: 'primary.dark',
                transform: 'scale(1.1)',
              },
              zIndex: 1300
            }}
          >
            <ChatIcon fontSize="large" />
          </IconButton>
        </Tooltip>
      </Zoom>

      {/* Chat Panel */}
      <Drawer
        anchor="right"
        open={isOpen}
        variant="persistent"
        sx={{
          '& .MuiDrawer-paper': {
            width: isMobile ? '100%' : chatWidth,
            boxSizing: 'border-box',
            height: '100vh',
            borderLeft: `1px solid ${theme.palette.divider}`,
          }
        }}
      >
        <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
          {/* Resize Handle */}
          {!isMobile && (
            <Box
              onMouseDown={handleMouseDown}
              sx={{
                position: 'absolute',
                left: 0,
                top: 0,
                bottom: 0,
                width: 4,
                cursor: 'ew-resize',
                bgcolor: 'transparent',
                '&:hover': {
                  bgcolor: 'primary.main',
                  opacity: 0.3
                }
              }}
            />
          )}

          {/* Header */}
          <Paper
            elevation={0}
            sx={{
              p: 2,
              borderBottom: 1,
              borderColor: 'divider',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}
          >
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <AiIcon color="primary" />
              <Typography variant="h6">AI Assistant</Typography>
            </Box>
            <Box sx={{ display: 'flex', gap: 1 }}>
              <Tooltip title="New Chat">
                <IconButton size="small" onClick={handleNewChat}>
                  <RefreshIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title="Close Chat">
                <IconButton size="small" onClick={() => setIsOpen(false)}>
                  <CloseIcon />
                </IconButton>
              </Tooltip>
            </Box>
          </Paper>

          {/* Messages Area */}
          <Box
            sx={{
              flexGrow: 1,
              overflow: 'auto',
              p: 2,
              bgcolor: 'grey.50',
              display: 'flex',
              flexDirection: 'column',
              gap: 2
            }}
          >
            {messages.map((message) => (
              <Fade in key={message.id}>
                <Box
                  sx={{
                    display: 'flex',
                    justifyContent: message.type === 'user' ? 'flex-end' : 'flex-start',
                    alignItems: 'flex-start',
                    gap: 1
                  }}
                >
                  {message.type === 'bot' && (
                    <Avatar
                      sx={{
                        bgcolor: 'primary.main',
                        width: 32,
                        height: 32
                      }}
                    >
                      <BotIcon fontSize="small" />
                    </Avatar>
                  )}

                  <Paper
                    elevation={1}
                    sx={{
                      p: 2,
                      maxWidth: '75%',
                      bgcolor: message.type === 'user' ? 'primary.main' : 'white',
                      color: message.type === 'user' ? 'white' : 'text.primary',
                      borderRadius: 2,
                      position: 'relative'
                    }}
                  >
                    {message.type === 'bot' && message.agent && (
                      <Chip
                        size="small"
                        label={message.agent}
                        sx={{ mb: 1, height: 20 }}
                        color="primary"
                        variant="outlined"
                      />
                    )}

                    {message.type === 'bot' ? (
                      <ReactMarkdown
                        components={{
                          p: ({ children }) => (
                            <Typography variant="body2" paragraph sx={{ mb: 1, '&:last-child': { mb: 0 } }}>
                              {children}
                            </Typography>
                          ),
                          strong: ({ children }) => (
                            <Typography component="span" variant="body2" fontWeight="bold">
                              {children}
                            </Typography>
                          ),
                          ul: ({ children }) => (
                            <Box component="ul" sx={{ pl: 2, mb: 1 }}>
                              {children}
                            </Box>
                          )
                        }}
                      >
                        {message.content}
                      </ReactMarkdown>
                    ) : (
                      <Typography variant="body2">
                        {message.content}
                      </Typography>
                    )}

                    <Box
                      sx={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        mt: 1,
                        pt: 1,
                        borderTop: 1,
                        borderColor: message.type === 'user' ? 'primary.light' : 'grey.200',
                        opacity: 0.7
                      }}
                    >
                      <Typography variant="caption">
                        {format(message.timestamp, 'HH:mm')}
                      </Typography>
                      <IconButton
                        size="small"
                        onClick={() => handleCopyMessage(message.content)}
                        sx={{
                          p: 0.5,
                          color: message.type === 'user' ? 'white' : 'text.secondary'
                        }}
                      >
                        <CopyIcon fontSize="small" />
                      </IconButton>
                    </Box>
                  </Paper>

                  {message.type === 'user' && (
                    <Avatar
                      sx={{
                        bgcolor: 'secondary.main',
                        width: 32,
                        height: 32
                      }}
                    >
                      <PersonIcon fontSize="small" />
                    </Avatar>
                  )}
                </Box>
              </Fade>
            ))}

            {isTyping && (
              <Fade in>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Avatar sx={{ bgcolor: 'primary.main', width: 32, height: 32 }}>
                    <BotIcon fontSize="small" />
                  </Avatar>
                  <Paper
                    elevation={1}
                    sx={{
                      p: 2,
                      bgcolor: 'white',
                      borderRadius: 2,
                      display: 'flex',
                      alignItems: 'center',
                      gap: 1
                    }}
                  >
                    <CircularProgress size={16} />
                    <Typography variant="body2" color="text.secondary">
                      AI is thinking...
                    </Typography>
                  </Paper>
                </Box>
              </Fade>
            )}

            <div ref={messagesEndRef} />
          </Box>

          {/* Suggested Prompts */}
          {messages.length <= 2 && (
            <Box
              sx={{
                p: 2,
                bgcolor: 'background.paper',
                borderTop: 1,
                borderColor: 'divider'
              }}
            >
              <Typography variant="caption" color="text.secondary" gutterBottom>
                Suggested searches:
              </Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, mt: 1 }}>
                {suggestedPrompts.map((prompt, index) => (
                  <Chip
                    key={index}
                    label={prompt}
                    size="small"
                    onClick={() => handlePromptClick(prompt)}
                    sx={{
                      cursor: 'pointer',
                      '&:hover': {
                        bgcolor: 'primary.light',
                        color: 'white'
                      }
                    }}
                  />
                ))}
              </Box>
            </Box>
          )}

          {/* Input Area */}
          <Paper
            elevation={2}
            sx={{
              p: 2,
              borderTop: 1,
              borderColor: 'divider',
              bgcolor: 'background.paper'
            }}
          >
            <Box sx={{ display: 'flex', gap: 1, alignItems: 'flex-end' }}>
              <TextField
                ref={inputRef}
                fullWidth
                multiline
                maxRows={4}
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                onKeyPress={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage();
                  }
                }}
                placeholder="Ask about investment opportunities..."
                variant="outlined"
                size="small"
                sx={{
                  '& .MuiOutlinedInput-root': {
                    borderRadius: 3,
                  }
                }}
              />

              <Box sx={{ display: 'flex', gap: 0.5 }}>
                <Tooltip title="Attach file">
                  <IconButton size="small" disabled>
                    <AttachFileIcon />
                  </IconButton>
                </Tooltip>

                <Tooltip title="Voice input">
                  <IconButton size="small" disabled>
                    <MicIcon />
                  </IconButton>
                </Tooltip>

                <Tooltip title="Send message">
                  <IconButton
                    color="primary"
                    onClick={handleSendMessage}
                    disabled={!inputMessage.trim() || isTyping}
                    sx={{
                      bgcolor: 'primary.main',
                      color: 'white',
                      '&:hover': {
                        bgcolor: 'primary.dark'
                      },
                      '&:disabled': {
                        bgcolor: 'grey.300'
                      }
                    }}
                  >
                    <SendIcon />
                  </IconButton>
                </Tooltip>
              </Box>
            </Box>
          </Paper>
        </Box>
      </Drawer>
    </>
  );
};

export default ChatInterface;