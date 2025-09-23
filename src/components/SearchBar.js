import React, { useState } from 'react';
import {
  Paper,
  InputBase,
  IconButton,
  Box,
  Select,
  MenuItem,
  FormControl
} from '@mui/material';
import {
  Search as SearchIcon,
  AutoAwesome as AutoAwesomeIcon
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';

const SearchContainer = styled(Paper)(({ theme }) => ({
  display: 'flex',
  alignItems: 'center',
  padding: '4px 8px',
  backgroundColor: theme.palette.mode === 'dark' ? '#2d2d30' : '#40414f',
  border: '1px solid rgba(255, 255, 255, 0.1)',
  borderRadius: theme.spacing(2),
  '&:hover': {
    border: '1px solid rgba(16, 163, 127, 0.5)',
  },
  '&:focus-within': {
    border: '1px solid #10a37f',
    boxShadow: '0 0 0 1px rgba(16, 163, 127, 0.2)',
  }
}));

const SearchInput = styled(InputBase)(({ theme }) => ({
  marginLeft: theme.spacing(1),
  flex: 1,
  color: '#ffffff',
  '& input': {
    padding: '8px 0',
    fontSize: '1rem',
    '&::placeholder': {
      color: '#8e8e93',
      opacity: 1,
    }
  }
}));

const ModeSelect = styled(Select)(({ theme }) => ({
  color: '#10a37f',
  fontSize: '0.875rem',
  '& .MuiSelect-select': {
    padding: '6px 32px 6px 12px',
    display: 'flex',
    alignItems: 'center',
    gap: theme.spacing(0.5),
  },
  '& .MuiOutlinedInput-notchedOutline': {
    border: 'none',
  },
  '&:hover .MuiOutlinedInput-notchedOutline': {
    border: 'none',
  },
  '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
    border: 'none',
  },
  '& .MuiSvgIcon-root': {
    color: '#10a37f',
  }
}));

function SearchBar({ onSearch }) {
  const [query, setQuery] = useState('');
  const [searchMode, setSearchMode] = useState('deep');

  const handleSearch = () => {
    if (query.trim()) {
      onSearch(query, searchMode);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  return (
    <Box sx={{ mb: 3 }}>
      <SearchContainer elevation={0}>
        <FormControl size="small">
          <ModeSelect
            value={searchMode}
            onChange={(e) => setSearchMode(e.target.value)}
            displayEmpty
          >
            <MenuItem value="deep">
              <AutoAwesomeIcon sx={{ fontSize: '1rem', mr: 0.5 }} />
              Deep Research
            </MenuItem>
            <MenuItem value="quick">
              <SearchIcon sx={{ fontSize: '1rem', mr: 0.5 }} />
              Quick Search
            </MenuItem>
          </ModeSelect>
        </FormControl>

        <SearchInput
          placeholder="Search for multifamily properties, markets, or investment opportunities..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyPress={handleKeyPress}
        />

        <IconButton
          onClick={handleSearch}
          sx={{
            p: '10px',
            color: '#10a37f',
            '&:hover': {
              backgroundColor: 'rgba(16, 163, 127, 0.1)',
            }
          }}
        >
          <SearchIcon />
        </IconButton>
      </SearchContainer>
    </Box>
  );
}

export default SearchBar;