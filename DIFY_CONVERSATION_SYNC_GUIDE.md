# Hướng dẫn setup Conversation Sync cho Dify Chatbot

## Tổng quan
Để tự động đồng bộ conversation ID giữa Dify chatbot và hệ thống Department-botchat, bạn cần thêm script monitoring vào Dify chatbot.

## Bước 1: Truy cập Dify Dashboard
1. Đăng nhập vào tài khoản Dify của bạn
2. Chọn chatbot cần setup
3. Vào phần "Settings" hoặc "Configuration"

## Bước 2: Thêm Custom Script
Trong phần custom script hoặc custom CSS/JS, thêm đoạn code sau:

```javascript
// Conversation ID Monitor for Department Botchat
(function() {
  'use strict';

  // Function to get conversation ID from Dify
  function getConversationId() {
    // Dify thường lưu conversation ID trong localStorage hoặc state
    // Thay đổi selector này theo cấu trúc của Dify
    const conversationElement = document.querySelector('[data-conversation-id]');
    if (conversationElement) {
      return conversationElement.getAttribute('data-conversation-id');
    }

    // Alternative: check localStorage
    const storedConversation = localStorage.getItem('dify_conversation_id');
    if (storedConversation) {
      return storedConversation;
    }

    // Alternative: check URL parameters
    const urlParams = new URLSearchParams(window.location.search);
    return urlParams.get('conversationId');
  }

  // Function to send conversation ID to parent window
  function sendConversationToParent(conversationId) {
    if (window.parent && conversationId) {
      window.parent.postMessage({
        type: 'DIFY_CONVERSATION_UPDATE',
        conversationId: conversationId,
        timestamp: new Date().toISOString()
      }, '*');
    }
  }

  // Monitor for conversation changes
  let lastConversationId = null;

  function checkConversationChange() {
    const currentConversationId = getConversationId();

    if (currentConversationId && currentConversationId !== lastConversationId) {
      console.log('Conversation ID changed:', currentConversationId);
      sendConversationToParent(currentConversationId);
      lastConversationId = currentConversationId;
    }
  }

  // Listen for parent window messages
  window.addEventListener('message', function(event) {
    if (event.data && event.data.type === 'INIT_CONVERSATION_MONITOR') {
      console.log('Conversation monitor initialized');

      // Start monitoring
      setInterval(checkConversationChange, 2000); // Check every 2 seconds

      // Initial check
      checkConversationChange();
    }
  });

  // Auto-start monitoring if parent window is available
  if (window.parent !== window) {
    setTimeout(() => {
      window.parent.postMessage({
        type: 'DIFY_MONITOR_READY'
      }, '*');
    }, 1000);
  }

})();
```

## Bước 3: Cấu hình Selector (quan trọng)
Bạn cần thay đổi phần `getConversationId()` để phù hợp với cách Dify lưu trữ conversation ID:

### Các cách phổ biến:
1. **Attribute trên element:**
   ```javascript
   const conversationElement = document.querySelector('[data-conversation-id]');
   return conversationElement?.getAttribute('data-conversation-id');
   ```

2. **localStorage:**
   ```javascript
   return localStorage.getItem('dify_conversation_id');
   ```

3. **React state hoặc internal variable:**
   ```javascript
   // Cần inspect Dify's internal state
   return window.__dify_conversation_id;
   ```

## Bước 4: Test
1. Lưu script vào Dify
2. Truy cập chatbot từ hệ thống Department-botchat
3. Mở Developer Console (F12)
4. Kiểm tra xem có message "Conversation monitor initialized" không
5. Chat với bot và xem conversation ID có được sync không

## Troubleshooting

### Không thấy message trong console:
- Kiểm tra xem script có được load không
- Đảm bảo parent window có thể nhận message

### Conversation ID không được detect:
- Inspect Dify's DOM để tìm nơi lưu conversation ID
- Thay đổi selector trong `getConversationId()`

### Sync không hoạt động:
- Kiểm tra CORS policy
- Đảm bảo parent window đang listen for messages
- Kiểm tra network tab xem có lỗi gì không

## Lưu ý bảo mật
- Script này chỉ nên được thêm vào trusted domains
- Không share script với người không đáng tin
- Regular audit script để đảm bảo không có vulnerabilities</content>
<parameter name="filePath">d:\Project\Department-botchat/DIFY_CONVERSATION_SYNC_GUIDE.md
