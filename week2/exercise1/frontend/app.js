import { configureMarkdown } from "./shared/lib/markdown.js";
import { createHealthBadge } from "./features/health/health.js";
import { createContextView } from "./features/context-view/contextView.js";
import { createImageAttach } from "./features/vision/imageAttach.js";
import { createChatController } from "./features/chat/chatController.js";

configureMarkdown();

const health = createHealthBadge();
const contextView = createContextView();
const imageAttach = createImageAttach();

createChatController({ contextView, imageAttach });
health.check();
