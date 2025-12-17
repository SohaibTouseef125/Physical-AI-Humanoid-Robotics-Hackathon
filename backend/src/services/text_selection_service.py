from typing import List, Optional
import logging
from datetime import datetime
from src.models.text_selection import TextSelection, TextSelectionCreate

logger = logging.getLogger(__name__)

class TextSelectionService:
    def __init__(self):
        # In a real implementation, this would connect to a database
        # For now, we'll use in-memory storage for demonstration
        self._storage = {}
        logger.info("TextSelectionService initialized")

    async def create_text_selection(self, text_selection_create: TextSelectionCreate) -> str:
        """Create a new text selection record and return its ID."""
        try:
            # Generate a unique ID (in a real implementation, this would come from the database)
            import uuid
            selection_id = str(uuid.uuid4())

            # Create the text selection object
            text_selection = TextSelection(
                id=selection_id,
                session_id=text_selection_create.session_id,
                selected_text=text_selection_create.selected_text,
                context_url=text_selection_create.context_url,
                question=text_selection_create.question,
                created_at=datetime.now(),
                metadata=text_selection_create.metadata
            )

            # Store in memory (in real implementation, save to database)
            self._storage[selection_id] = text_selection

            logger.info(f"Created text selection with ID: {selection_id}")
            return selection_id
        except Exception as e:
            logger.error(f"Error creating text selection: {str(e)}")
            raise

    async def get_text_selection_by_id(self, selection_id: str) -> Optional[TextSelection]:
        """Get a text selection by its ID."""
        try:
            text_selection = self._storage.get(selection_id)
            return text_selection
        except Exception as e:
            logger.error(f"Error getting text selection {selection_id}: {str(e)}")
            raise

    async def get_text_selections_by_session(self, session_id: str) -> List[TextSelection]:
        """Get all text selections for a session."""
        try:
            selections = [
                selection for selection in self._storage.values()
                if selection.session_id == session_id
            ]
            return selections
        except Exception as e:
            logger.error(f"Error getting text selections for session {session_id}: {str(e)}")
            raise