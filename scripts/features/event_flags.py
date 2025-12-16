from scripts.utils.logger import logger

class EventFlags:
    @staticmethod
    def extract_event_flags(events_data):
        """Extract and flag events"""
        flags = {}
        
        try:
            for event in events_data:
                event_type = event.get('type', 'UNKNOWN').upper()
                stock = event.get('stock', 'UNKNOWN')
                
                if stock not in flags:
                    flags[stock] = {
                        'has_ipo': False,
                        'has_rights': False,
                        'has_dividend': False,
                        'has_news': False,
                        'event_types': [],
                    }
                
                if event_type == 'IPO':
                    flags[stock]['has_ipo'] = True
                elif event_type == 'RIGHTS':
                    flags[stock]['has_rights'] = True
                elif event_type == 'DIVIDEND':
                    flags[stock]['has_dividend'] = True
                elif event_type == 'NEWS':
                    flags[stock]['has_news'] = True
                
                flags[stock]['event_types'].append(event_type)
        except Exception as e:
            logger.error(f'Event flag extraction failed: {str(e)}')
        
        return flags
