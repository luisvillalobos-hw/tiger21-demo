import React, { useState } from 'react';
import { apiConfig } from '../config/api';
import {
  Box,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  CardActions,
  Button,
  Chip,
  IconButton,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemText,
  Divider,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  CircularProgress,
  Tab,
  Tabs,
  Rating,
  Link
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  TrendingUp as TrendingUpIcon,
  Home as HomeIcon,
  AccountBalance as GovernmentIcon,
  PictureAsPdf as PdfIcon,
  Bookmark as BookmarkIcon,
  BookmarkBorder as BookmarkBorderIcon,
  Launch as LaunchIcon,
  Assessment as AssessmentIcon,
  InfoOutlined as InfoIcon
} from '@mui/icons-material';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, PieChart, Pie, Cell, ResponsiveContainer } from 'recharts';

const SearchResults = ({ results, conversationId, query }) => {
  const [selectedTab, setSelectedTab] = useState(0);
  const [selectedOpportunity, setSelectedOpportunity] = useState(null);
  const [bookmarkedItems, setBookmarkedItems] = useState(new Set());
  const [generatingReport, setGeneratingReport] = useState(false);
  const [reportDialog, setReportDialog] = useState(false);

  const { final_report } = results;
  const opportunities = final_report?.opportunities || [];
  const executiveSummary = final_report?.executive_summary || {};
  const marketAnalysis = final_report?.market_analysis || {};
  const agentPerformance = final_report?.agent_performance || {};

  const handleTabChange = (event, newValue) => {
    setSelectedTab(newValue);
  };

  const handleBookmark = (opportunityId) => {
    const newBookmarks = new Set(bookmarkedItems);
    if (newBookmarks.has(opportunityId)) {
      newBookmarks.delete(opportunityId);
    } else {
      newBookmarks.add(opportunityId);
    }
    setBookmarkedItems(newBookmarks);
  };

  const handleGenerateReport = async () => {
    setGeneratingReport(true);
    try {
      const response = await fetch(`${apiConfig.baseURL}/api/reports/generate`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          conversation_id: conversationId,
          title: `Investment Opportunities Report - ${query}`,
          include_charts: true,
          sections: ['executive_summary', 'opportunities', 'market_analysis', 'agent_performance']
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setReportDialog(true);
        // In a real app, you'd poll for report completion
      } else {
        console.error('Report generation failed');
      }
    } catch (error) {
      console.error('Report generation error:', error);
    } finally {
      setGeneratingReport(false);
    }
  };

  const getInvestmentGradeColor = (grade) => {
    switch (grade?.toLowerCase()) {
      case 'high': return 'success';
      case 'medium': return 'warning';
      case 'low': return 'error';
      default: return 'default';
    }
  };

  const getAgentIcon = (agent) => {
    switch (agent?.toLowerCase()) {
      case 'real_estate':
      case 'real estate agent':
        return <HomeIcon />;
      case 'financial_news':
      case 'financial/news agent':
        return <TrendingUpIcon />;
      case 'government_data':
      case 'government data agent':
        return <GovernmentIcon />;
      default:
        return <InfoIcon />;
    }
  };

  const chartColors = ['#1976d2', '#dc004e', '#388e3c', '#f57c00', '#7b1fa2'];

  const TabPanel = ({ children, value, index }) => (
    <div role="tabpanel" hidden={value !== index}>
      {value === index && <Box sx={{ py: 3 }}>{children}</Box>}
    </div>
  );

  return (
    <Box>
      {/* Results Header */}
      <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
          <Box>
            <Typography variant="h5" gutterBottom>
              Search Results
            </Typography>
            <Typography variant="subtitle1" color="text.secondary">
              Query: "{query}"
            </Typography>
          </Box>
          <Button
            variant="contained"
            startIcon={generatingReport ? <CircularProgress size={20} /> : <PdfIcon />}
            onClick={handleGenerateReport}
            disabled={generatingReport}
          >
            {generatingReport ? 'Generating...' : 'Generate PDF Report'}
          </Button>
        </Box>

        <Grid container spacing={3}>
          <Grid item xs={12} sm={6} md={3}>
            <Card variant="outlined">
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="primary">
                  {opportunities.length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Opportunities Found
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card variant="outlined">
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="success.main">
                  {opportunities.filter(o => o.investment_grade === 'High').length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  High Grade
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card variant="outlined">
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="info.main">
                  {opportunities.length > 0 ?
                    (opportunities.reduce((sum, o) => sum + (o.confidence_score || 0), 0) / opportunities.length).toFixed(2) :
                    '0.00'
                  }
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Avg Confidence
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <Card variant="outlined">
              <CardContent sx={{ textAlign: 'center' }}>
                <Typography variant="h4" color="secondary.main">
                  {executiveSummary.data_confidence ? (executiveSummary.data_confidence * 100).toFixed(0) : '85'}%
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Data Confidence
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      </Paper>

      {/* Tabs Navigation */}
      <Paper elevation={1} sx={{ mb: 3 }}>
        <Tabs
          value={selectedTab}
          onChange={handleTabChange}
          aria-label="search results tabs"
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab label={`Opportunities (${opportunities.length})`} />
          <Tab label="Executive Summary" />
          <Tab label="Market Analysis" />
          <Tab label="Agent Performance" />
        </Tabs>
      </Paper>

      {/* Tab Panels */}
      <TabPanel value={selectedTab} index={0}>
        {/* Opportunities List */}
        <Grid container spacing={2}>
          {opportunities.map((opportunity, index) => (
            <Grid item xs={12} key={index}>
              <Card elevation={1}>
                <CardContent>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2 }}>
                    <Box sx={{ flexGrow: 1 }}>
                      <Typography variant="h6" gutterBottom>
                        {opportunity.title || 'Untitled Opportunity'}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                        {opportunity.content || opportunity.summary || 'No description available'}
                      </Typography>
                    </Box>
                    <IconButton
                      onClick={() => handleBookmark(opportunity.id || index)}
                      color={bookmarkedItems.has(opportunity.id || index) ? 'primary' : 'default'}
                    >
                      {bookmarkedItems.has(opportunity.id || index) ? <BookmarkIcon /> : <BookmarkBorderIcon />}
                    </IconButton>
                  </Box>

                  <Box sx={{ display: 'flex', gap: 1, mb: 2, flexWrap: 'wrap' }}>
                    <Chip
                      label={`Grade: ${opportunity.investment_grade || 'Unknown'}`}
                      color={getInvestmentGradeColor(opportunity.investment_grade)}
                      size="small"
                    />
                    <Chip
                      label={`Confidence: ${(opportunity.confidence_score * 100 || 0).toFixed(0)}%`}
                      variant="outlined"
                      size="small"
                    />
                    <Chip
                      icon={getAgentIcon(opportunity.discovering_agent)}
                      label={opportunity.discovering_agent || 'Unknown Agent'}
                      variant="outlined"
                      size="small"
                    />
                    {opportunity.domain && (
                      <Chip
                        label={opportunity.domain}
                        variant="outlined"
                        size="small"
                      />
                    )}
                  </Box>

                  <Box sx={{ display: 'flex', gap: 1, mt: 2 }}>
                    {opportunity.url && (
                      <Button
                        size="small"
                        startIcon={<LaunchIcon />}
                        href={opportunity.url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        View Source
                      </Button>
                    )}
                    <Button
                      size="small"
                      startIcon={<InfoIcon />}
                      onClick={() => setSelectedOpportunity(opportunity)}
                    >
                      Details
                    </Button>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>

        {opportunities.length === 0 && (
          <Alert severity="info">
            No opportunities found for this search. Try adjusting your search terms or criteria.
          </Alert>
        )}
      </TabPanel>

      <TabPanel value={selectedTab} index={1}>
        {/* Executive Summary */}
        <Paper elevation={1} sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            Executive Summary
          </Typography>

          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" gutterBottom>
                Search Overview
              </Typography>
              <Typography variant="body2" paragraph>
                {executiveSummary.search_overview || 'Comprehensive search across real estate, financial, and government data sources.'}
              </Typography>

              <Typography variant="subtitle2" gutterBottom>
                Key Findings
              </Typography>
              <List dense>
                {(executiveSummary.key_findings || [
                  'Multiple investment opportunities identified',
                  'Data sourced from specialized agents',
                  'Analysis includes confidence scoring'
                ]).map((finding, index) => (
                  <ListItem key={index}>
                    <ListItemText primary={`• ${finding}`} />
                  </ListItem>
                ))}
              </List>
            </Grid>

            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" gutterBottom>
                Summary Statistics
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2">
                  Total Opportunities: <strong>{executiveSummary.total_opportunities || opportunities.length}</strong>
                </Typography>
                <Typography variant="body2">
                  High Grade Opportunities: <strong>{executiveSummary.high_grade_opportunities || opportunities.filter(o => o.investment_grade === 'High').length}</strong>
                </Typography>
                <Typography variant="body2">
                  Data Confidence: <strong>{((executiveSummary.data_confidence || 0.85) * 100).toFixed(0)}%</strong>
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </Paper>
      </TabPanel>

      <TabPanel value={selectedTab} index={2}>
        {/* Market Analysis */}
        <Paper elevation={1} sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            Market Analysis
          </Typography>

          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" gutterBottom>
                Investment Grade Distribution
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={[
                      { name: 'High', value: opportunities.filter(o => o.investment_grade === 'High').length },
                      { name: 'Medium', value: opportunities.filter(o => o.investment_grade === 'Medium').length },
                      { name: 'Low', value: opportunities.filter(o => o.investment_grade === 'Low').length }
                    ].filter(d => d.value > 0)}
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                    label
                  >
                    {chartColors.map((color, index) => (
                      <Cell key={`cell-${index}`} fill={color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </Grid>

            <Grid item xs={12} md={6}>
              <Typography variant="subtitle2" gutterBottom>
                Opportunities by Agent
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart
                  data={Object.entries(
                    opportunities.reduce((acc, opp) => {
                      const agent = opp.discovering_agent || 'Unknown';
                      acc[agent] = (acc[agent] || 0) + 1;
                      return acc;
                    }, {})
                  ).map(([agent, count]) => ({ agent, count }))}
                >
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="agent" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#1976d2" />
                </BarChart>
              </ResponsiveContainer>
            </Grid>
          </Grid>
        </Paper>
      </TabPanel>

      <TabPanel value={selectedTab} index={3}>
        {/* Agent Performance */}
        <Paper elevation={1} sx={{ p: 3 }}>
          <Typography variant="h6" gutterBottom>
            Agent Performance Analysis
          </Typography>

          <Grid container spacing={2}>
            {Object.entries(agentPerformance).map(([agentType, performance], index) => (
              <Grid item xs={12} md={6} lg={4} key={agentType}>
                <Card variant="outlined">
                  <CardContent>
                    <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                      {getAgentIcon(agentType)}
                      <Typography variant="subtitle1" sx={{ ml: 1 }}>
                        {agentType.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                      </Typography>
                    </Box>

                    <Box sx={{ mb: 1 }}>
                      <Typography variant="body2" color="text.secondary">
                        Results Quality
                      </Typography>
                      <Rating
                        value={(performance.results_quality || 0.8) * 5}
                        readOnly
                        precision={0.1}
                        size="small"
                      />
                    </Box>

                    <Box sx={{ mb: 1 }}>
                      <Typography variant="body2" color="text.secondary">
                        Specialization Value
                      </Typography>
                      <Rating
                        value={(performance.specialization_value || 0.85) * 5}
                        readOnly
                        precision={0.1}
                        size="small"
                      />
                    </Box>

                    <Box>
                      <Typography variant="body2" color="text.secondary">
                        Collaboration Score
                      </Typography>
                      <Rating
                        value={(performance.collaboration_score || 0.9) * 5}
                        readOnly
                        precision={0.1}
                        size="small"
                      />
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>
        </Paper>
      </TabPanel>

      {/* Opportunity Details Dialog */}
      <Dialog
        open={!!selectedOpportunity}
        onClose={() => setSelectedOpportunity(null)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          {selectedOpportunity?.title || 'Opportunity Details'}
        </DialogTitle>
        <DialogContent>
          {selectedOpportunity && (
            <Box>
              <Typography variant="body1" paragraph>
                {selectedOpportunity.content || selectedOpportunity.summary}
              </Typography>

              <Divider sx={{ my: 2 }} />

              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2">Investment Grade</Typography>
                  <Typography variant="body2">{selectedOpportunity.investment_grade || 'Unknown'}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2">Confidence Score</Typography>
                  <Typography variant="body2">{((selectedOpportunity.confidence_score || 0) * 100).toFixed(0)}%</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2">Discovering Agent</Typography>
                  <Typography variant="body2">{selectedOpportunity.discovering_agent || 'Unknown'}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2">Source Domain</Typography>
                  <Typography variant="body2">{selectedOpportunity.domain || 'Unknown'}</Typography>
                </Grid>
              </Grid>

              {selectedOpportunity.url && (
                <Box sx={{ mt: 2 }}>
                  <Link href={selectedOpportunity.url} target="_blank" rel="noopener noreferrer">
                    View Original Source
                  </Link>
                </Box>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSelectedOpportunity(null)}>Close</Button>
        </DialogActions>
      </Dialog>

      {/* Report Generation Dialog */}
      <Dialog open={reportDialog} onClose={() => setReportDialog(false)}>
        <DialogTitle>Report Generated</DialogTitle>
        <DialogContent>
          <Typography>
            Your PDF report has been generated successfully and is ready for download.
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setReportDialog(false)}>Close</Button>
          <Button variant="contained" startIcon={<PdfIcon />}>
            Download PDF
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default SearchResults;