import { configureMarkdown } from "./shared/lib/markdown.js";
import { createHealthBadge } from "./features/health/health.js";
import { createContextView } from "./features/context-view/contextView.js";
import { createAssistantPanel } from "./features/assistants/assistants.js";
import { createChatController } from "./features/chat/chatController.js";

configureMarkdown();

const health = createHealthBadge();
const contextView = createContextView();
const assistants = createAssistantPanel();

createChatController({
  contextView,
  getAssistantId: () => assistants.getSelectedId(),
});
health.check();
assistants.refresh();
