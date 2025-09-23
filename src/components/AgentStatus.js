import React, { useState, useEffect } from 'react';
import { apiConfig } from '../config/api';
import {
  Box,
  Paper,
  Typography,
  LinearProgress,
  Grid,
  Card,
  CardContent,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Collapse,
  IconButton,
  Alert
} from '@mui/material';
import {
  SmartToy as RobotIcon,
  Home as HomeIcon,
  TrendingUp as TrendingUpIcon,
  AccountBalance as GovernmentIcon,
  Psychology as SynthesisIcon,
  AccountTree as OrchestratorIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon,
  CheckCircle as CheckIcon,
  PlayCircle as PlayIcon,
  HourglassEmpty as WaitingIcon,
  Error as ErrorIcon
} from '@mui/icons-material';
import io from 'socket.io-client';

const AgentStatus = ({ conversationId }) => {
  const [agentStatuses, setAgentStatuses] = useState({});
  const [searchStatus, setSearchStatus] = useState('running');
  const [logs, setLogs] = useState([]);
  const [expandedLogs, setExpandedLogs] = useState(false);
  const [socket, setSocket] = useState(null);

  const agentConfigs = {
    orchestrator: {
      name: 'Orchestrator Agent',
      icon: OrchestratorIcon,
      color: 'primary',
      description: 'Coordinates search and distributes tasks'
    },
    real_estate: {
      name: 'Real Estate Agent',
      icon: HomeIcon,
      color: 'success',
      description: 'Searches property listings and real estate platforms'
    },
    financial_news: {
      name: 'Financial/News Agent',
      icon: TrendingUpIcon,
      color: 'warning',
      description: 'Searches financial news and M&A databases'
    },
    government_data: {
      name: 'Government Data Agent',
      icon: GovernmentIcon,
      color: 'disabled',
      description: 'Temporarily disabled to improve result quality'
    },
    synthesis: {
      name: 'Synthesis Agent',
      icon: SynthesisIcon,
      color: 'secondary',
      description: 'Analyzes and synthesizes all collected data'
    }
  };

  useEffect(() => {
    // Initialize agent statuses
    const initialStatuses = {};
    Object.keys(agentConfigs).forEach(agentId => {
      initialStatuses[agentId] = {
        status: 'waiting',
        progress: 0,
        message: 'Waiting to start...',
        startTime: null,
        completedTime: null
      };
    });
    setAgentStatuses(initialStatuses);

    // Set up WebSocket connection for real-time updates
    const newSocket = io(`${apiConfig.socketURL}/ws/conversation/${conversationId}`, {
      transports: ['websocket']
    });

    newSocket.on('connect', () => {
      console.log('Connected to WebSocket');
      addLog('Connected to real-time updates', 'info');
    });

    newSocket.on('agent_update', (data) => {
      console.log('Agent update:', data);
      updateAgentStatus(data.agent_id, data.status, data.message, data.progress);
      addLog(`${agentConfigs[data.agent_id]?.name}: ${data.message}`, 'info');
    });

    newSocket.on('search_complete', (data) => {
      console.log('Search complete:', data);
      setSearchStatus('completed');
      addLog('Search completed successfully!', 'success');
    });

    newSocket.on('search_error', (data) => {
      console.log('Search error:', data);
      setSearchStatus('failed');
      addLog(`Search failed: ${data.error}`, 'error');
    });

    newSocket.on('disconnect', () => {
      console.log('Disconnected from WebSocket');
      addLog('Disconnected from real-time updates', 'warning');
    });

    setSocket(newSocket);

    // Poll for status updates as fallback
    const pollStatus = async () => {
      try {
        const response = await fetch(`${apiConfig.baseURL}/api/search/${conversationId}/status`);
        if (response.ok) {
          const data = await response.json();

          // Update agent statuses based on API response
          if (data.agents) {
            Object.entries(data.agents).forEach(([agentId, agentData]) => {
              updateAgentStatus(
                agentId,
                agentData.status,
                agentData.current_task || agentData.message || 'Processing...',
                agentData.progress || 0
              );
            });
          }

          if (data.status === 'completed') {
            setSearchStatus('completed');
          } else if (data.status === 'failed') {
            setSearchStatus('failed');
          }
        }
      } catch (error) {
        console.error('Status polling error:', error);
      }
    };

    // Start with orchestrator
    updateAgentStatus('orchestrator', 'running', 'Analyzing query and planning search...', 10);

    // Poll every 2 seconds
    const pollInterval = setInterval(pollStatus, 2000);

    return () => {
      clearInterval(pollInterval);
      if (newSocket) {
        newSocket.disconnect();
      }
    };
  }, [conversationId]);

  const updateAgentStatus = (agentId, status, message, progress = 0) => {
    setAgentStatuses(prev => ({
      ...prev,
      [agentId]: {
        ...prev[agentId],
        status,
        message,
        progress,
        startTime: prev[agentId]?.startTime || (status === 'running' ? Date.now() : null),
        completedTime: status === 'completed' ? Date.now() : prev[agentId]?.completedTime
      }
    }));
  };

  const addLog = (message, type = 'info') => {
    const timestamp = new Date().toLocaleTimeString();
    setLogs(prev => [...prev, { message, type, timestamp }]);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckIcon color="success" />;
      case 'running':
        return <PlayIcon color="primary" />;
      case 'failed':
        return <ErrorIcon color="error" />;
      default:
        return <WaitingIcon color="disabled" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'running':
        return 'primary';
      case 'failed':
        return 'error';
      default:
        return 'default';
    }
  };

  const calculateOverallProgress = () => {
    const statusWeights = {
      orchestrator: 10,
      real_estate: 25,
      financial_news: 25,
      government_data: 25,
      synthesis: 15
    };

    let totalProgress = 0;
    let totalWeight = 0;

    Object.entries(agentStatuses).forEach(([agentId, status]) => {
      const weight = statusWeights[agentId] || 0;
      totalWeight += weight;

      if (status.status === 'completed') {
        totalProgress += weight;
      } else if (status.status === 'running') {
        totalProgress += (status.progress / 100) * weight;
      }
    });

    return totalWeight > 0 ? (totalProgress / totalWeight) * 100 : 0;
  };

  const overallProgress = calculateOverallProgress();

  return (
    <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
          <RobotIcon sx={{ mr: 1 }} />
          Multi-Agent Search Progress
        </Typography>

        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="body2" color="text.secondary">
              Overall Progress
            </Typography>
            <Typography variant="body2" color="text.secondary">
              {Math.round(overallProgress)}%
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={overallProgress}
            sx={{ height: 8, borderRadius: 4 }}
          />
        </Box>

        <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
          <Chip
            label={`Status: ${searchStatus}`}
            color={getStatusColor(searchStatus)}
            variant="outlined"
          />
          <Chip
            label={`Conversation: ${conversationId}`}
            variant="outlined"
            size="small"
          />
        </Box>
      </Box>

      <Grid container spacing={2}>
        {Object.entries(agentConfigs).map(([agentId, config]) => {
          const status = agentStatuses[agentId] || {};
          const IconComponent = config.icon;

          return (
            <Grid item xs={12} md={6} lg={4} key={agentId}>
              <Card variant="outlined" sx={{ height: '100%' }}>
                <CardContent>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <IconComponent sx={{ mr: 1, color: `${config.color}.main` }} />
                    <Typography variant="subtitle1" component="div" sx={{ flexGrow: 1 }}>
                      {config.name}
                    </Typography>
                    {getStatusIcon(status.status)}
                  </Box>

                  <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                    {config.description}
                  </Typography>

                  <Box sx={{ mb: 1 }}>
                    <Typography variant="body2" color="text.primary">
                      {status.message || 'Waiting...'}
                    </Typography>
                  </Box>

                  {status.status === 'running' && (
                    <LinearProgress
                      variant="indeterminate"
                      sx={{ mt: 1, height: 4, borderRadius: 2 }}
                    />
                  )}

                  {status.completedTime && status.startTime && (
                    <Typography variant="caption" color="text.secondary">
                      Duration: {Math.round((status.completedTime - status.startTime) / 1000)}s
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          );
        })}
      </Grid>

      {/* Activity Logs */}
      <Box sx={{ mt: 3 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
          <Typography variant="subtitle2">
            Activity Log ({logs.length})
          </Typography>
          <IconButton
            size="small"
            onClick={() => setExpandedLogs(!expandedLogs)}
            sx={{ ml: 1 }}
          >
            {expandedLogs ? <ExpandLessIcon /> : <ExpandMoreIcon />}
          </IconButton>
        </Box>

        <Collapse in={expandedLogs}>
          <Paper variant="outlined" sx={{ maxHeight: 200, overflow: 'auto' }}>
            <List dense>
              {logs.slice(-10).reverse().map((log, index) => (
                <ListItem key={index} divider>
                  <ListItemText
                    primary={log.message}
                    secondary={log.timestamp}
                    primaryTypographyProps={{
                      variant: 'body2',
                      color: log.type === 'error' ? 'error' : 'text.primary'
                    }}
                  />
                </ListItem>
              ))}
              {logs.length === 0 && (
                <ListItem>
                  <ListItemText
                    primary="No activity yet..."
                    primaryTypographyProps={{ color: 'text.secondary' }}
                  />
                </ListItem>
              )}
            </List>
          </Paper>
        </Collapse>
      </Box>
    </Paper>
  );
};

export default AgentStatus;