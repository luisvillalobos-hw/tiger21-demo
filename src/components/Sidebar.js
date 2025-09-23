import React, { useState } from 'react';
import {
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  IconButton,
  Typography,
  Box,
  Divider,
  Button,
  Menu,
  MenuItem
} from '@mui/material';
import {
  Add as AddIcon,
  Chat as ChatIcon,
  MoreVert as MoreVertIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  Settings as SettingsIcon,
  Logout as LogoutIcon
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';

const StyledDrawer = styled(Drawer)(({ theme }) => ({
  width: 260,
  flexShrink: 0,
  '& .MuiDrawer-paper': {
    width: 260,
    boxSizing: 'border-box',
    backgroundColor: '#f7f7f8',
    borderRight: '1px solid #e5e5e5',
    overflow: 'hidden',
  },
}));

const SidebarHeader = styled(Box)(({ theme }) => ({
  padding: theme.spacing(2),
  borderBottom: '1px solid #e5e5e5',
}));

const ConversationList = styled(List)(({ theme }) => ({
  flex: 1,
  overflow: 'auto',
  padding: theme.spacing(1),
  '&::-webkit-scrollbar': {
    width: '6px',
  },
  '&::-webkit-scrollbar-track': {
    background: 'transparent',
  },
  '&::-webkit-scrollbar-thumb': {
    background: 'rgba(0, 0, 0, 0.1)',
    borderRadius: '3px',
    '&:hover': {
      background: 'rgba(0, 0, 0, 0.2)',
    }
  },
}));

const ConversationItem = styled(ListItem)(({ theme, active }) => ({
  padding: 0,
  marginBottom: theme.spacing(0.5),
  '& .MuiListItemButton-root': {
    borderRadius: theme.spacing(1),
    padding: theme.spacing(1, 1.5),
    backgroundColor: active ? '#ffffff' : 'transparent',
    border: active ? '1px solid #d1d5db' : '1px solid transparent',
    '&:hover': {
      backgroundColor: active ? '#ffffff' : '#ebebeb',
    },
  },
}));

const SidebarFooter = styled(Box)(({ theme }) => ({
  padding: theme.spacing(1),
  borderTop: '1px solid #e5e5e5',
}));

const UserSection = styled(Box)(({ theme }) => ({
  display: 'flex',
  alignItems: 'center',
  padding: theme.spacing(1),
  borderRadius: theme.spacing(1),
  cursor: 'pointer',
  '&:hover': {
    backgroundColor: '#ebebeb',
  },
}));

function Sidebar({ conversations, activeConversationId, onSelectConversation, onNewConversation }) {
  const [menuAnchor, setMenuAnchor] = useState(null);
  const [conversationMenus, setConversationMenus] = useState({});
  const [userMenuAnchor, setUserMenuAnchor] = useState(null);

  const handleConversationMenu = (event, conversationId) => {
    event.stopPropagation();
    setConversationMenus({
      ...conversationMenus,
      [conversationId]: event.currentTarget
    });
  };

  const handleCloseConversationMenu = (conversationId) => {
    setConversationMenus({
      ...conversationMenus,
      [conversationId]: null
    });
  };

  const handleUserMenu = (event) => {
    setUserMenuAnchor(event.currentTarget);
  };

  const handleCloseUserMenu = () => {
    setUserMenuAnchor(null);
  };

  const truncateText = (text, maxLength = 40) => {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));

    if (diffInDays === 0) return 'Today';
    if (diffInDays === 1) return 'Yesterday';
    if (diffInDays < 7) return `${diffInDays} days ago`;
    return date.toLocaleDateString();
  };

  return (
    <StyledDrawer variant="permanent" anchor="left">
      <Box sx={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
        <SidebarHeader>
          <Button
            fullWidth
            startIcon={<AddIcon />}
            onClick={onNewConversation}
            sx={{
              justifyContent: 'flex-start',
              color: '#000000',
              backgroundColor: 'transparent',
              border: '1px solid #d1d5db',
              textTransform: 'none',
              fontWeight: 500,
              '&:hover': {
                backgroundColor: '#f3f4f6',
              }
            }}
          >
            New chat
          </Button>
        </SidebarHeader>

        <ConversationList>
          {conversations.map((conversation) => (
            <ConversationItem
              key={conversation.id}
              active={conversation.id === activeConversationId}
            >
              <ListItemButton
                onClick={() => onSelectConversation(conversation.id)}
                sx={{ position: 'relative' }}
              >
                <ListItemIcon sx={{ minWidth: 36 }}>
                  <ChatIcon sx={{ fontSize: 20, color: '#6b7280' }} />
                </ListItemIcon>
                <ListItemText
                  primary={
                    <Typography
                      sx={{
                        fontSize: '0.875rem',
                        fontWeight: 400,
                        color: '#000000',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {truncateText(conversation.title)}
                    </Typography>
                  }
                  secondary={
                    <Typography
                      sx={{
                        fontSize: '0.75rem',
                        color: '#6b7280',
                      }}
                    >
                      {formatDate(conversation.updatedAt)}
                    </Typography>
                  }
                />
                <IconButton
                  size="small"
                  onClick={(e) => handleConversationMenu(e, conversation.id)}
                  sx={{
                    opacity: 0,
                    transition: 'opacity 0.2s',
                    '.MuiListItem-root:hover &': {
                      opacity: 1,
                    },
                    color: '#6b7280',
                  }}
                >
                  <MoreVertIcon fontSize="small" />
                </IconButton>
              </ListItemButton>

              <Menu
                anchorEl={conversationMenus[conversation.id]}
                open={Boolean(conversationMenus[conversation.id])}
                onClose={() => handleCloseConversationMenu(conversation.id)}
                anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
                transformOrigin={{ vertical: 'top', horizontal: 'left' }}
              >
                <MenuItem onClick={() => handleCloseConversationMenu(conversation.id)}>
                  <ListItemIcon>
                    <EditIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText>Rename</ListItemText>
                </MenuItem>
                <MenuItem onClick={() => handleCloseConversationMenu(conversation.id)}>
                  <ListItemIcon>
                    <DeleteIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText>Delete</ListItemText>
                </MenuItem>
              </Menu>
            </ConversationItem>
          ))}
        </ConversationList>

        <SidebarFooter>
          <UserSection onClick={handleUserMenu}>
            <Box
              sx={{
                width: 32,
                height: 32,
                borderRadius: '50%',
                backgroundColor: '#10a37f',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                mr: 2,
              }}
            >
              <Typography sx={{ color: '#ffffff', fontSize: '0.875rem', fontWeight: 600 }}>
                U
              </Typography>
            </Box>
            <Typography sx={{ fontSize: '0.875rem', fontWeight: 500, color: '#000000' }}>
              User
            </Typography>
          </UserSection>

          <Menu
            anchorEl={userMenuAnchor}
            open={Boolean(userMenuAnchor)}
            onClose={handleCloseUserMenu}
            anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
          >
            <MenuItem onClick={handleCloseUserMenu}>
              <ListItemIcon>
                <SettingsIcon fontSize="small" />
              </ListItemIcon>
              <ListItemText>Settings</ListItemText>
            </MenuItem>
            <MenuItem onClick={handleCloseUserMenu}>
              <ListItemIcon>
                <LogoutIcon fontSize="small" />
              </ListItemIcon>
              <ListItemText>Log out</ListItemText>
            </MenuItem>
          </Menu>
        </SidebarFooter>
      </Box>
    </StyledDrawer>
  );
}

export default Sidebar;