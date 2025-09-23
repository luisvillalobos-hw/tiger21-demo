import React, { useState } from 'react';
import { apiConfig } from '../config/api';
import {
  Box,
  Paper,
  TextField,
  Button,
  Grid,
  Typography,
  Alert,
  CircularProgress,
  Chip,
  FormControlLabel,
  Switch
} from '@mui/material';
import {
  Search as SearchIcon,
  TrendingUp as TrendingUpIcon,
  Home as HomeIcon,
  AccountBalance as GovernmentIcon,
  Business as BusinessIcon
} from '@mui/icons-material';
import AgentStatus from './AgentStatus';
import SearchResults from './SearchResults';

const SearchInterface = ({ searchQueryFromChat }) => {
  const [query, setQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const [searchResults, setSearchResults] = useState(null);
  const [conversationId, setConversationId] = useState(null);
  const [error, setError] = useState(null);
  const [includeCharts, setIncludeCharts] = useState(true);

  // Handle search queries from chat
  React.useEffect(() => {
    if (searchQueryFromChat && typeof searchQueryFromChat === 'string' && searchQueryFromChat.trim()) {
      setQuery(searchQueryFromChat);
      // Auto-trigger search when query comes from chat
      setTimeout(() => {
        handleSearch(searchQueryFromChat);
      }, 100);
    }
  }, [searchQueryFromChat]);

  const exampleQueries = [
    'Multifamily properties in Los Angeles',
    'LIHTC opportunities in Texas',
    'Industrial real estate deals Chicago',
    'Affordable housing development NYC',
    'Commercial property acquisitions Miami'
  ];

  const handleSearch = async (searchQuery = null) => {
    const queryToUse = searchQuery || query;

    // Debug logging
    console.log('handleSearch called with:', { searchQuery, query, queryToUse, typeOfQueryToUse: typeof queryToUse });

    // Ensure queryToUse is a string and has content
    if (!queryToUse || typeof queryToUse !== 'string' || !queryToUse.trim()) {
      console.warn('Invalid query detected:', { queryToUse, type: typeof queryToUse });
      setError('Please enter a search query');
      return;
    }

    setIsSearching(true);
    setError(null);
    setSearchResults(null);
    setConversationId(null);

    try {
      // Start the search
      const response = await fetch(`${apiConfig.baseURL}/api/search/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: queryToUse,
          include_charts: includeCharts,
          agent_config: {
            real_estate: { enabled: true },
            financial_news: { enabled: true },
            government_data: { enabled: false }
          }
        }),
      });

      if (!response.ok) {
        throw new Error(`Search failed: ${response.statusText}`);
      }

      const data = await response.json();
      setConversationId(data.conversation_id);

      // Poll for results
      const pollResults = async () => {
        try {
          const statusResponse = await fetch(
            `${apiConfig.baseURL}/api/search/${data.conversation_id}/status`
          );

          if (statusResponse.ok) {
            const statusData = await statusResponse.json();

            if (statusData.status === 'completed') {
              // Get final results
              const resultsResponse = await fetch(
                `${apiConfig.baseURL}/api/search/${data.conversation_id}/results`
              );

              if (resultsResponse.ok) {
                const results = await resultsResponse.json();
                setSearchResults(results);
                setIsSearching(false);
                return;
              }
            } else if (statusData.status === 'failed') {
              setError('Search failed. Please try again.');
              setIsSearching(false);
              return;
            }
          }

          // Continue polling
          setTimeout(pollResults, 2000);
        } catch (err) {
          console.error('Polling error:', err);
          setTimeout(pollResults, 3000);
        }
      };

      // Start polling after a short delay
      setTimeout(pollResults, 1000);

    } catch (err) {
      console.error('Search error:', err);
      setError(err.message);
      setIsSearching(false);
    }
  };

  const handleExampleClick = (exampleQuery) => {
    setQuery(exampleQuery);
  };

  const handleNewSearch = () => {
    setQuery('');
    setSearchResults(null);
    setConversationId(null);
    setError(null);
    setIsSearching(false);
  };

  return (
    <Box>
      {/* Search Input Section */}
      <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={8}>
            <TextField
              fullWidth
              label="Search for investment opportunities"
              placeholder="e.g., 'Multifamily properties in Los Angeles' or 'LIHTC opportunities in Texas'"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={(e) => {
                if (e.key === 'Enter') {
                  handleSearch();
                }
              }}
              disabled={isSearching}
              variant="outlined"
              size="large"
              InputProps={{
                sx: { fontSize: '1.1rem' }
              }}
            />
          </Grid>
          <Grid item xs={12} md={4}>
            <Box sx={{ display: 'flex', gap: 1, flexDirection: { xs: 'column', md: 'row' } }}>
              <Button
                variant="contained"
                size="large"
                onClick={() => handleSearch()}
                disabled={isSearching || !query.trim()}
                startIcon={isSearching ? <CircularProgress size={20} /> : <SearchIcon />}
                sx={{ minWidth: '120px' }}
              >
                {isSearching ? 'Searching...' : 'Search'}
              </Button>
              {(searchResults || isSearching) && (
                <Button
                  variant="outlined"
                  size="large"
                  onClick={handleNewSearch}
                  disabled={isSearching}
                  sx={{ minWidth: '120px' }}
                >
                  New Search
                </Button>
              )}
            </Box>
          </Grid>
        </Grid>

        {/* Search Options */}
        <Box sx={{ mt: 2 }}>
          <FormControlLabel
            control={
              <Switch
                checked={includeCharts}
                onChange={(e) => setIncludeCharts(e.target.checked)}
                disabled={isSearching}
              />
            }
            label="Include charts and visualizations in report"
          />
        </Box>

        {/* Example Queries */}
        {!isSearching && !searchResults && (
          <Box sx={{ mt: 3 }}>
            <Typography variant="subtitle2" gutterBottom color="text.secondary">
              Try these example searches:
            </Typography>
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
              {exampleQueries.map((example, index) => (
                <Chip
                  key={index}
                  label={example}
                  onClick={() => handleExampleClick(example)}
                  clickable
                  variant="outlined"
                  size="small"
                  sx={{ mb: 1 }}
                />
              ))}
            </Box>
          </Box>
        )}
      </Paper>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Agent Status */}
      {isSearching && conversationId && (
        <AgentStatus conversationId={conversationId} />
      )}

      {/* Search Results */}
      {searchResults && (
        <SearchResults
          results={searchResults}
          conversationId={conversationId}
          query={query}
        />
      )}

      {/* Agent Information */}
      <Paper elevation={1} sx={{ p: 2, mt: 3, bgcolor: 'grey.50' }}>
        <Typography variant="h6" gutterBottom sx={{ display: 'flex', alignItems: 'center' }}>
          <BusinessIcon sx={{ mr: 1 }} />
          ADK Multi-Agent Search System
        </Typography>
        <Grid container spacing={2}>
          <Grid item xs={12} sm={4}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <HomeIcon sx={{ mr: 1, color: 'primary.main' }} />
              <Typography variant="body2">
                <strong>Real Estate Agent:</strong> Property listings, market data
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={12} sm={4}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <TrendingUpIcon sx={{ mr: 1, color: 'secondary.main' }} />
              <Typography variant="body2">
                <strong>Financial Agent:</strong> M&A deals, market analysis
              </Typography>
            </Box>
          </Grid>
          <Grid item xs={12} sm={4}>
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <GovernmentIcon sx={{ mr: 1, color: 'grey.400' }} />
              <Typography variant="body2" sx={{ color: 'grey.500' }}>
                <strong>Government Agent:</strong> Temporarily disabled
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </Paper>
    </Box>
  );
};

export default SearchInterface;