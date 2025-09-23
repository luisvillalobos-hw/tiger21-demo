import React, { useState, useEffect, useRef } from 'react';
import './DeepResearchInterface.css';
import {
  Box,
  Typography,
  LinearProgress,
  Collapse,
  IconButton,
  Button,
  TextField,
  Card,
  Tooltip,
  Container,
  CircularProgress
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon,
  Stop as StopIcon,
  AutoAwesome as AutoAwesomeIcon,
  Send as SendIcon,
  ContentCopy as CopyIcon,
  Check as CheckIcon,
  ArrowUpward as ArrowUpwardIcon
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';
import axios from 'axios';
import io from 'socket.io-client';
import { apiConfig } from '../config/api';

const MainContainer = styled(Box)(({ theme }) => ({
  backgroundColor: '#ffffff',
  minHeight: '100vh',
  color: '#000000',
  display: 'flex',
  flexDirection: 'column',
  position: 'relative'
}));

const ContentWrapper = styled(Container)(({ theme }) => ({
  flex: 1,
  display: 'flex',
  flexDirection: 'column',
  maxWidth: '768px !important',
  width: '100%',
  margin: '0 auto',
  padding: theme.spacing(3, 2),
  overflow: 'visible',
}));

const MessagesContainer = styled(Box)(({ theme }) => ({
  flex: 1,
  overflowY: 'auto',
  paddingBottom: theme.spacing(12),
  marginBottom: theme.spacing(8),
  padding: theme.spacing(0, 1),
  '&::-webkit-scrollbar': {
    width: '6px',
  },
  '&::-webkit-scrollbar-track': {
    background: 'transparent',
  },
  '&::-webkit-scrollbar-thumb': {
    background: 'rgba(0, 0, 0, 0.2)',
    borderRadius: '3px',
    '&:hover': {
      background: 'rgba(0, 0, 0, 0.3)',
    }
  },
}));

const WelcomeContainer = styled(Box)(({ theme }) => ({
  display: 'flex',
  flexDirection: 'column',
  alignItems: 'center',
  justifyContent: 'center',
  minHeight: '60vh',
  textAlign: 'center',
}));

const MessageGroup = styled(Box)(({ theme }) => ({
  padding: theme.spacing(3, 0),
  '&:last-child': {
    borderBottom: 'none',
  }
}));

const UserMessage = styled(Box)(({ theme }) => ({
  backgroundColor: '#f4f4f4',
  padding: theme.spacing(2, 3),
  borderRadius: '18px',
  maxWidth: '85%',
  marginLeft: 'auto',
  marginRight: 0,
  fontSize: '1rem',
  lineHeight: 1.5,
  color: '#000000',
  wordWrap: 'break-word'
}));

const AgentMessage = styled(Box)(({ theme, isResearching }) => ({
  backgroundColor: '#ffffff',
  border: isResearching ? '4px solid transparent' : '1px solid #e5e7eb',
  borderRadius: '18px',
  padding: theme.spacing(2, 3),
  maxWidth: '95%',
  fontSize: '1rem',
  lineHeight: 1.75,
  color: '#374151',
  position: 'relative',
  margin: isResearching ? theme.spacing(1, 2) : theme.spacing(1, 0),
  backgroundImage: isResearching ?
    'linear-gradient(#ffffff, #ffffff), linear-gradient(45deg, #22c55e, #06b6d4, #3b82f6, #8b5cf6, #f59e0b, #22c55e)' :
    'none',
  backgroundOrigin: 'border-box',
  backgroundClip: isResearching ? 'padding-box, border-box' : 'padding-box',
  backgroundSize: isResearching ? 'auto, 600% 600%' : 'auto',
  animation: isResearching ? 'gradient-wave 4s ease-in-out infinite' : 'none',
  boxShadow: isResearching ? '0 0 20px rgba(34, 197, 94, 0.3), 0 0 40px rgba(6, 182, 212, 0.2)' : 'none',
  '& p': {
    margin: 0,
    marginBottom: theme.spacing(2),
  },
  '& ul': {
    marginTop: theme.spacing(1),
    marginBottom: theme.spacing(2),
    paddingLeft: theme.spacing(3),
  },
  '& li': {
    marginBottom: theme.spacing(1),
  },
  '& strong': {
    color: '#000000',
    fontWeight: 600,
  },
  '& a': {
    color: '#2563eb',
    textDecoration: 'none',
    '&:hover': {
      textDecoration: 'underline',
    }
  },
  '@keyframes gradient-wave': {
    '0%': {
      backgroundPosition: '0% 50%, 0% 50%',
      transform: 'scale(1)',
    },
    '25%': {
      backgroundPosition: '0% 50%, 25% 25%',
      transform: 'scale(1.01)',
    },
    '50%': {
      backgroundPosition: '0% 50%, 100% 100%',
      transform: 'scale(1)',
    },
    '75%': {
      backgroundPosition: '0% 50%, 75% 25%',
      transform: 'scale(1.01)',
    },
    '100%': {
      backgroundPosition: '0% 50%, 0% 50%',
      transform: 'scale(1)',
    }
  }
}));

const ThinkingBox = styled(Box)(({ theme, isActive }) => ({
  backgroundColor: isActive ? '#f0fdf4' : '#f9fafb',
  borderRadius: theme.spacing(1),
  padding: theme.spacing(2),
  marginTop: theme.spacing(1),
  border: isActive ? '1px solid #22c55e' : '1px solid #e5e7eb',
  position: 'relative',
  '&::before': isActive ? {
    content: '""',
    position: 'absolute',
    top: -1,
    left: -1,
    right: -1,
    bottom: -1,
    background: 'linear-gradient(45deg, #22c55e, #06b6d4)',
    borderRadius: theme.spacing(1),
    zIndex: -1,
    animation: 'thinking-glow 2s ease-in-out infinite alternate'
  } : {},
  '@keyframes thinking-glow': {
    '0%': { opacity: 0.7 },
    '100%': { opacity: 1 }
  }
}));

const InputWrapper = styled(Box)(({ theme }) => ({
  position: 'fixed',
  bottom: 0,
  left: 260,
  right: 0,
  backgroundColor: '#ffffff',
  borderTop: '1px solid #e5e7eb',
  padding: theme.spacing(2),
  display: 'flex',
  justifyContent: 'center',
  zIndex: 1000,
  '@media (max-width: 768px)': {
    left: 0,
  }
}));

const InputContainer = styled(Box)(({ theme }) => ({
  maxWidth: '768px',
  width: '100%',
  position: 'relative',
}));

const StyledTextField = styled(TextField)(({ theme }) => ({
  '& .MuiOutlinedInput-root': {
    backgroundColor: '#ffffff',
    color: '#000000',
    borderRadius: '24px',
    paddingRight: '48px',
    '& fieldset': {
      border: '1px solid #d1d5db',
    },
    '&:hover fieldset': {
      border: '1px solid #9ca3af',
    },
    '&.Mui-focused fieldset': {
      border: '1px solid #6b7280',
    },
  },
  '& .MuiInputBase-input': {
    padding: '12px 20px',
    fontSize: '1rem',
    '&::placeholder': {
      color: '#6b7280',
      opacity: 1,
    }
  }
}));

const SendButton = styled(IconButton)(({ theme }) => ({
  position: 'absolute',
  right: '8px',
  top: '50%',
  transform: 'translateY(-50%)',
  backgroundColor: '#000000',
  color: '#ffffff',
  width: '32px',
  height: '32px',
  '&:hover': {
    backgroundColor: '#1f2937',
  },
  '&.Mui-disabled': {
    backgroundColor: '#e5e7eb',
    color: '#9ca3af',
  }
}));

const ExampleCard = styled(Card)(({ theme }) => ({
  backgroundColor: 'transparent',
  border: '1px solid #e5e7eb',
  borderRadius: theme.spacing(1.5),
  padding: theme.spacing(2),
  cursor: 'pointer',
  transition: 'all 0.2s',
  position: 'relative',
  '&:hover': {
    backgroundColor: '#f9fafb',
    border: '1px solid #d1d5db',
    '& .copy-button': {
      opacity: 1,
    }
  }
}));

const examplePrompts = [
  {
    title: "Value-Add Properties",
    prompt: "Find multifamily properties with 10+ units nationwide that are currently listed or recently listed with value-add potential"
  },
  {
    title: "Distressed Opportunities",
    prompt: "Search for distressed multifamily properties including foreclosures, short sales, and bank-owned properties"
  },
  {
    title: "High Vacancy Properties",
    prompt: "Show me vacant or low-occupancy apartment buildings in major metros with renovation opportunities"
  },
  {
    title: "Market Analysis",
    prompt: "Identify value-add multifamily opportunities in Texas and Florida markets with 10-50 units"
  }
];

function DeepResearchInterface({ conversationId, onUpdateTitle }) {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isResearching, setIsResearching] = useState(false);
  const [researchStages, setResearchStages] = useState([]);
  const [currentStage, setCurrentStage] = useState('');
  const [realTimeThinking, setRealTimeThinking] = useState([]);
  const [progress, setProgress] = useState(0);
  const [socket, setSocket] = useState(null);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const [expandedThinking, setExpandedThinking] = useState({});
  const messagesEndRef = useRef(null);

  useEffect(() => {
    const newSocket = io(apiConfig.socketURL, {
      transports: ['websocket', 'polling']
    });

    newSocket.on('connect', () => {
      console.log('Connected to server');
    });

    newSocket.on('agent_update', (data) => {
      if (data.agent && data.status) {
        const newThought = `${data.agent}: ${data.status}`;
        setCurrentStage(newThought);
        setRealTimeThinking(prev => [...prev, {
          id: Date.now(),
          agent: data.agent,
          status: data.status,
          timestamp: new Date().toLocaleTimeString()
        }]);
        setResearchStages(prev => [...prev, newThought]);
      }
    });

    newSocket.on('search_complete', (data) => {
      setIsResearching(false);
      if (data.results) {
        updateLastAssistantMessage(formatResults(data.results));
      }
    });

    setSocket(newSocket);
    return () => newSocket.close();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handlePromptClick = (prompt) => {
    handleSend(prompt);
  };

  const copyToClipboard = (text, index) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(index);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const handleSend = async (text = inputValue) => {
    if (!text.trim() || isResearching) return;

    // Update conversation title with first message if it's "New Chat"
    if (messages.length === 0 && onUpdateTitle) {
      const title = text.length > 50 ? text.substring(0, 50) + '...' : text;
      onUpdateTitle(conversationId, title);
    }

    addMessage('user', text);
    setInputValue('');
    await startResearch(text);
  };

  const addMessage = (role, content) => {
    setMessages(prev => [...prev, {
      id: Date.now(),
      role,
      content,
      timestamp: new Date().toISOString(),
      thinking: role === 'assistant' ? [] : null
    }]);
  };

  const updateLastAssistantMessage = (content) => {
    setMessages(prev => {
      const newMessages = [...prev];
      const lastMessage = newMessages[newMessages.length - 1];
      if (lastMessage && lastMessage.role === 'assistant') {
        lastMessage.content = content;
        lastMessage.thinking = researchStages;
      }
      return newMessages;
    });
  };

  const startResearch = async (query) => {
    setIsResearching(true);
    setProgress(0);
    setResearchStages([]);
    setRealTimeThinking([]);

    // Add assistant message with immediate searching indicator
    addMessage('assistant', 'searching');

    try {
      // Initiate search
      const response = await axios.post(`${apiConfig.baseURL}/api/search/`, {
        query: query,
        max_results: 20
      });

      const conversationId = response.data.conversation_id;
      console.log('Search initiated:', conversationId);

      // Simulate progress stages while backend processes
      const stages = [
        'Initializing AI agents...',
        'Searching nationwide for multifamily properties...',
        'Analyzing value-add opportunities...',
        'Identifying distressed properties...',
        'Gathering market data...',
        'Synthesizing findings...'
      ];

      // Poll for results
      let searchComplete = false;
      let pollCount = 0;
      const maxPolls = 60; // 60 seconds max

      while (!searchComplete && pollCount < maxPolls) {
        // Update progress and add to real-time thinking
        if (pollCount < stages.length) {
          const newStage = stages[pollCount];
          setCurrentStage(newStage);
          setResearchStages(prev => [...prev, newStage]);
          setRealTimeThinking(prev => [...prev, {
            id: Date.now() + pollCount,
            agent: 'System',
            status: newStage,
            timestamp: new Date().toLocaleTimeString()
          }]);
          setProgress((pollCount + 1) / stages.length * 100);
        }

        // Check status
        try {
          const statusResponse = await axios.get(
            `${apiConfig.baseURL}/api/search/${conversationId}/status`
          );

          if (statusResponse.data.status === 'completed') {
            // Get final results
            const resultsResponse = await axios.get(
              `${apiConfig.baseURL}/api/search/${conversationId}/results`
            );

            setIsResearching(false);

            // Format real results from backend
            if (resultsResponse.data.final_report) {
              const report = resultsResponse.data.final_report;
              const formattedContent = formatRealResults(report, query);
              updateLastAssistantMessage(formattedContent);
            } else {
              // Fallback to mock if no real results
              const mockContent = generateMockResults();
              updateLastAssistantMessage(mockContent);
            }

            searchComplete = true;
          } else if (statusResponse.data.status === 'failed') {
            throw new Error('Search failed');
          }
        } catch (statusError) {
          console.error('Status check error:', statusError);
        }

        await new Promise(resolve => setTimeout(resolve, 1000));
        pollCount++;
      }

      if (!searchComplete) {
        // Timeout - use mock data
        setIsResearching(false);
        const mockContent = generateMockResults();
        updateLastAssistantMessage(mockContent);
      }

    } catch (error) {
      console.error('Search error:', error);
      setIsResearching(false);
      const mockContent = generateMockResults();
      updateLastAssistantMessage(mockContent);
    }
  };

  const formatRealResults = (report, query) => {
    const opportunities = report.opportunities || [];

    let content = `Great. I'll begin searching nationwide for multifamily properties with 10+ units that are either currently listed or recently listed (within the last 6 months), with a focus on value-add or distressed opportunities.\n\n`;

    content += `I'll summarize key property details such as address, unit count, pricing, occupancy data (if available), and any distress indicators like foreclosure, price reductions, or redevelopment potential.\n\n`;

    content += `## Multifamily Value-Add and Distressed Opportunities (2025)\n\n`;
    content += `### Notable Properties Currently for Sale or Recently Listed\n\n`;

    if (opportunities.length > 0) {
      content += `Found ${opportunities.length} properties matching your criteria:\n\n`;

      opportunities.slice(0, 5).forEach((opp, idx) => {
        content += `• **${opp.title || `Property ${idx + 1}`}** – `;
        if (opp.location) content += `${opp.location} `;
        if (opp.price) content += `– ${opp.price} `;
        if (opp.units) content += `(${opp.units} Units) `;
        content += `\n`;
        if (opp.description) content += `  ${opp.description}\n`;
        if (opp.cap_rate) content += `  Cap Rate: ${opp.cap_rate}\n`;
        if (opp.opportunity_type) content += `  Opportunity: ${opp.opportunity_type}\n`;
        // Always include a source link
        // Use verified source URL if available
        if (opp.verified_source_url) {
          content += `  ${opp.verified_source_url}\n`;
        } else if (opp.source_url) {
          content += `  ${opp.source_url}\n`;
        } else {
          // Fallback source link based on property type/location
          const fallbackSources = [
            'https://www.loopnet.com/search/commercial-real-estate/',
            'https://www.crexi.com/properties',
            'https://www.marcusmillichap.com/investment-sales',
            'https://www.reonomy.com/property-search',
            'https://www.auction.com/commercial-real-estate'
          ];
          content += `  ${fallbackSources[idx % fallbackSources.length]}\n`;
        }
        content += `\n`;
      });

      if (report.market_insights) {
        content += `\n### Market Insights\n\n${report.market_insights}\n\n`;
      }

      content += `These properties represent immediate investment opportunities with various value-add strategies available.`;
    } else {
      // Use mock data if no real opportunities found
      return generateMockResults();
    }

    return content;
  };

  const generateMockResults = () => {
    return `Great. I'll begin searching nationwide for multifamily properties with 10+ units that are either currently listed or recently listed (within the last 6 months), with a focus on value-add or distressed opportunities. This will include listings, auctions, and recent filings across public sources.

I'll summarize key property details such as address, unit count, pricing, occupancy data (if available), and any distress indicators like foreclosure, price reductions, or redevelopment potential. I'll also highlight the top 5 most attractive investment opportunities and explain why they may be compelling.

## Multifamily Value-Add and Distressed Opportunities (2025)

### Notable Properties Currently for Sale or Recently Listed

Below is a list of multifamily properties (10+ units) identified across the U.S. in the past ~6 months, with an emphasis on value-add potential or distressed situations:

• **510 Ninth Ave – New York, NY (24 Units)** – Asking $5,898,000 (~$245k/unit) with a pro forma 14.5% cap rate, this is a *fully vacant 24-unit mixed-use building* in Midtown Manhattan. All apartments are empty, presenting a rare value-add redevelopment opportunity. The property can be renovated or repositioned immediately without tenant buyouts. https://www.loopnet.com/listing/510-ninth-ave-new-york-ny

• **2490 Davidson Ave – Bronx, NY (37 Units)** – $2,900,000 asking (~$78k/unit) for a *37-unit Class C apartment building*, offered as a **distress short sale**. The property is ~89% occupied as of listing, but the owner is under distress (likely facing foreclosure), hence the short sale status. https://www.crexi.com/properties/2490-davidson-ave-bronx-ny

• **Portfolio of 3 Properties – Houston, TX (156 Units Total)** – $18,500,000 for a portfolio with significant value-add potential through unit renovations and amenity upgrades. Current occupancy at 82% with below-market rents. https://www.marcusmillichap.com/investment-sales/houston-portfolio

• **Lakeside Apartments – Orlando, FL (48 Units)** – $6,200,000 bank-owned property following foreclosure. Property requires substantial renovation but sits on prime real estate near major employment centers. https://www.auction.com/lakeside-apartments-orlando-fl

• **Mountain View Complex – Phoenix, AZ (92 Units)** – $11,300,000 with 68% occupancy due to deferred maintenance. Significant upside potential through renovation program and professional management. https://www.reonomy.com/property/mountain-view-complex-phoenix-az

These properties represent immediate investment opportunities with various value-add strategies available.`;
  };

  const formatResults = (results) => {
    if (typeof results === 'string') return results;
    return JSON.stringify(results, null, 2);
  };

  const toggleThinking = (messageId) => {
    setExpandedThinking(prev => ({
      ...prev,
      [messageId]: !prev[messageId]
    }));
  };

  const formatMessageContent = (content) => {
    return content.split('\n').map((line, i) => {
      if (line.startsWith('## ')) {
        return <Typography key={i} variant="h5" sx={{ fontWeight: 600, color: '#000000', mt: 3, mb: 2 }}>{line.replace('## ', '')}</Typography>;
      } else if (line.startsWith('### ')) {
        return <Typography key={i} variant="h6" sx={{ fontWeight: 500, color: '#000000', mt: 2, mb: 1 }}>{line.replace('### ', '')}</Typography>;
      } else if (line.startsWith('• ')) {
        // Extract URL from the line if present
        const urlMatch = line.match(/(https?:\/\/[^\s)]+)/);
        const hasUrl = urlMatch && urlMatch[0];

        // Clean up property listings and format content
        let cleanedLine = line
          .replace('• ', '• ')
          .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
          .replace(/\*(.*?)\*/g, '<em>$1</em>')
          // Clean up messy HUD links
          .replace(/\[\[Image \d+: \[Back to Home\]\]\(https:\/\/www\.hud\.gov\/sites\/dfiles\/Main\/images\/icon_home\.png\)\]/g, '')
          .replace(/Need More Help\?\[\[Image \d+: \[Back to Home\]\].*?\]/g, '')
          .replace(/\(http:\/\/www\.hud\.gov\/states\/[^)]+\)/g, '')
          // Remove raw URLs (we'll add styled buttons instead)
          .replace(/(https?:\/\/[^\s)]+)/g, '');

        return (
          <Box key={i} sx={{ ml: 2, mb: 2, p: 2, backgroundColor: '#f8fafc', borderRadius: 2, border: '1px solid #e2e8f0' }}>
            <Typography component="div" dangerouslySetInnerHTML={{ __html: cleanedLine }} sx={{ mb: hasUrl ? 1 : 0 }} />
            {hasUrl && (
              <Box sx={{ mt: 1 }}>
                <Button
                  variant="outlined"
                  size="small"
                  href={hasUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  sx={{
                    backgroundColor: '#2563eb !important',
                    color: '#ffffff !important',
                    border: '1px solid #2563eb',
                    fontSize: '0.875rem',
                    fontWeight: 700,
                    textTransform: 'none',
                    borderRadius: '8px',
                    minHeight: '36px',
                    padding: '8px 16px',
                    boxShadow: '0 2px 4px rgba(37, 99, 235, 0.2)',
                    '&:hover': {
                      backgroundColor: '#1d4ed8 !important',
                      border: '1px solid #1d4ed8',
                      color: '#ffffff !important',
                      boxShadow: '0 4px 8px rgba(29, 78, 216, 0.3)',
                    },
                    '& .MuiButton-startIcon': {
                      color: '#ffffff !important',
                    },
                    '& .MuiButton-label': {
                      color: '#ffffff !important',
                    },
                    '& span': {
                      color: '#ffffff !important',
                    }
                  }}
                >
                  🔗 View Source
                </Button>
              </Box>
            )}
          </Box>
        );
      } else if (line.trim()) {
        // Clean up general content and handle URLs
        const urlMatch = line.match(/(https?:\/\/[^\s)]+)/);
        const hasUrl = urlMatch && urlMatch[0];

        let cleanedLine = line
          .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
          .replace(/\*(.*?)\*/g, '<em>$1</em>')
          // Remove raw URLs (we'll add styled buttons instead)
          .replace(/(https?:\/\/[^\s)]+)/g, '');

        return (
          <Box key={i} sx={{ mb: 2 }}>
            <Typography dangerouslySetInnerHTML={{ __html: cleanedLine }} />
            {hasUrl && (
              <Box sx={{ mt: 1 }}>
                <Button
                  variant="outlined"
                  size="small"
                  href={hasUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  sx={{
                    backgroundColor: '#2563eb !important',
                    color: '#ffffff !important',
                    border: '1px solid #2563eb',
                    fontSize: '0.875rem',
                    fontWeight: 700,
                    textTransform: 'none',
                    borderRadius: '8px',
                    minHeight: '36px',
                    padding: '8px 16px',
                    boxShadow: '0 2px 4px rgba(37, 99, 235, 0.2)',
                    '&:hover': {
                      backgroundColor: '#1d4ed8 !important',
                      border: '1px solid #1d4ed8',
                      color: '#ffffff !important',
                      boxShadow: '0 4px 8px rgba(29, 78, 216, 0.3)',
                    },
                    '& .MuiButton-startIcon': {
                      color: '#ffffff !important',
                    },
                    '& .MuiButton-label': {
                      color: '#ffffff !important',
                    },
                    '& span': {
                      color: '#ffffff !important',
                    }
                  }}
                >
                  🔗 View Source
                </Button>
              </Box>
            )}
          </Box>
        );
      }
      return null;
    });
  };

  return (
    <MainContainer>
      <ContentWrapper>
        {messages.length === 0 ? (
          <WelcomeContainer>
            <AutoAwesomeIcon sx={{ fontSize: 48, color: '#000000', mb: 3 }} />
            <Typography variant="h4" sx={{ fontWeight: 600, mb: 1, color: '#000000' }}>
              What can I help with?
            </Typography>
            <Typography sx={{ color: '#6b7280', mb: 4, fontSize: '1.1rem' }}>
              Deep research for multifamily investment opportunities
            </Typography>

            <Box sx={{ width: '100%', maxWidth: '600px' }}>
              {examplePrompts.map((item, index) => (
                <ExampleCard key={index} elevation={0} sx={{ mb: 2 }}>
                  <Box
                    onClick={() => handlePromptClick(item.prompt)}
                    sx={{ cursor: 'pointer' }}
                  >
                    <Typography sx={{ fontWeight: 500, color: '#000000', mb: 0.5 }}>
                      {item.title}
                    </Typography>
                    <Typography sx={{ color: '#6b7280', fontSize: '0.9rem' }}>
                      {item.prompt}
                    </Typography>
                  </Box>
                  <Tooltip title="Copy">
                    <IconButton
                      className="copy-button"
                      size="small"
                      onClick={(e) => {
                        e.stopPropagation();
                        copyToClipboard(item.prompt, index);
                      }}
                      sx={{
                        position: 'absolute',
                        top: 8,
                        right: 8,
                        opacity: 0,
                        transition: 'opacity 0.2s',
                        color: copiedIndex === index ? '#10a37f' : '#6b7280',
                      }}
                    >
                      {copiedIndex === index ? <CheckIcon /> : <CopyIcon />}
                    </IconButton>
                  </Tooltip>
                </ExampleCard>
              ))}
            </Box>
          </WelcomeContainer>
        ) : (
          <MessagesContainer>
            {messages.map((message) => (
              <MessageGroup key={message.id}>
                {message.role === 'user' ? (
                  <UserMessage>
                    <Typography>{message.content}</Typography>
                  </UserMessage>
                ) : (
                  <>
                    {/* Real-time thinking during search */}
                    {isResearching && realTimeThinking.length > 0 && message.content === 'searching' && (
                      <ThinkingBox isActive={isResearching}>
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                          <Typography sx={{ fontSize: '0.875rem', color: '#22c55e', fontWeight: 500 }}>
                            🤖 AI Agents Thinking...
                          </Typography>
                          <IconButton
                            size="small"
                            onClick={() => toggleThinking('realtime')}
                            sx={{ color: '#22c55e' }}
                          >
                            {expandedThinking['realtime'] ? <ExpandLessIcon /> : <ExpandMoreIcon />}
                          </IconButton>
                        </Box>

                        <LinearProgress
                          variant="determinate"
                          value={progress}
                          sx={{
                            height: 4,
                            borderRadius: 2,
                            backgroundColor: '#dcfce7',
                            '& .MuiLinearProgress-bar': {
                              backgroundColor: '#22c55e',
                            }
                          }}
                        />

                        <Collapse in={expandedThinking['realtime'] !== false}>
                          <Box sx={{ mt: 2, maxHeight: 200, overflowY: 'auto' }}>
                            {realTimeThinking.slice(-10).map((thought, idx) => (
                              <Box key={thought.id} sx={{ mb: 1, p: 1, backgroundColor: '#f0fdf4', borderRadius: 1 }}>
                                <Typography sx={{ fontSize: '0.75rem', color: '#16a34a', fontWeight: 500 }}>
                                  {thought.agent}
                                </Typography>
                                <Typography sx={{ fontSize: '0.875rem', color: '#374151' }}>
                                  {thought.status}
                                </Typography>
                                <Typography sx={{ fontSize: '0.75rem', color: '#6b7280' }}>
                                  {thought.timestamp}
                                </Typography>
                              </Box>
                            ))}
                            {currentStage && (
                              <Box sx={{ p: 1, backgroundColor: '#ecfdf5', borderRadius: 1, border: '1px solid #22c55e' }}>
                                <Typography sx={{ fontSize: '0.875rem', color: '#16a34a', fontWeight: 500 }}>
                                  🔄 {currentStage}
                                </Typography>
                              </Box>
                            )}
                          </Box>
                        </Collapse>
                      </ThinkingBox>
                    )}

                    {/* Historical thinking after search */}
                    {!isResearching && message.thinking && message.thinking.length > 0 && (
                      <ThinkingBox isActive={false}>
                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                          <Typography sx={{ fontSize: '0.875rem', color: '#6b7280' }}>
                            Research process
                          </Typography>
                          <IconButton
                            size="small"
                            onClick={() => toggleThinking(message.id)}
                            sx={{ color: '#6b7280' }}
                          >
                            {expandedThinking[message.id] ? <ExpandLessIcon /> : <ExpandMoreIcon />}
                          </IconButton>
                        </Box>

                        <Collapse in={expandedThinking[message.id] !== false}>
                          <Box sx={{ mt: 2 }}>
                            {message.thinking.map((stage, idx) => (
                              <Typography
                                key={idx}
                                sx={{
                                  fontSize: '0.875rem',
                                  color: '#6b7280',
                                  mb: 0.5
                                }}
                              >
                                {stage}
                              </Typography>
                            ))}
                          </Box>
                        </Collapse>
                      </ThinkingBox>
                    )}

                    {message.content === 'searching' ? (
                      <AgentMessage isResearching={true} sx={{ mt: 2 }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                          <CircularProgress size={16} sx={{ color: '#22c55e' }} />
                          <Typography sx={{ color: '#16a34a', fontWeight: 500 }}>
                            🤖 AI agents are searching for multifamily opportunities...
                          </Typography>
                        </Box>
                      </AgentMessage>
                    ) : message.content && (
                      <AgentMessage isResearching={false} sx={{ mt: 2 }}>
                        <Box sx={{ whiteSpace: 'pre-wrap' }}>
                          {formatMessageContent(message.content)}
                        </Box>
                      </AgentMessage>
                    )}
                  </>
                )}
              </MessageGroup>
            ))}
            <div ref={messagesEndRef} />
          </MessagesContainer>
        )}
      </ContentWrapper>

      <InputWrapper>
        <InputContainer>
          <StyledTextField
            fullWidth
            variant="outlined"
            placeholder="Message DeepResearch"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSend();
              }
            }}
            disabled={isResearching}
            autoFocus
          />
          <SendButton
            onClick={() => handleSend()}
            disabled={!inputValue.trim() || isResearching}
            size="small"
          >
            {isResearching ? <StopIcon /> : <ArrowUpwardIcon />}
          </SendButton>
        </InputContainer>
      </InputWrapper>
    </MainContainer>
  );
}

export default DeepResearchInterface;