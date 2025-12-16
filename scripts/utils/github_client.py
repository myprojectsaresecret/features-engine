import os
import json
from github import Github
from scripts.utils.logger import logger

def get_github_client_sync():
    """Synchronous GitHub client using PyGithub"""
    token = os.getenv('GH_PAT')
    if not token:
        raise ValueError('GH_PAT environment variable not set')
    
    return Github(token)

class GitHubDataLake:
    def __init__(self):
        self.gh = get_github_client_sync()
        self.owner = os.getenv('DATA_LAKE_OWNER')
        if not self.owner:
            raise ValueError('DATA_LAKE_OWNER environment variable not set')
        
        self.repo_name = os.getenv('DATA_LAKE_REPO', 'nepse-data-lake')
        self.branch = os.getenv('DATA_LAKE_BRANCH', 'develop')
        
        # Get the repo
        self.repo = self.gh.get_user(self.owner).get_repo(self.repo_name)
    
    def read_file(self, file_path):
        """Read JSON file from Data Lake"""
        try:
            logger.info(f'Reading from Account 4: {file_path}')
            content = self.repo.get_contents(file_path, ref=self.branch)
            data = json.loads(content.decoded_content.decode())  # decode bytes
            logger.info(f'Successfully read {file_path}')
            return data
        except Exception as e:
            logger.error(f'Failed to read {file_path}: {str(e)}')
            return None
    
    def write_file(self, file_path, data, commit_message):
        """Write JSON file to Data Lake"""
        try:
            logger.info(f'📝 Writing to Account 4: {file_path}')
            
            # Prepare content
            file_content = json.dumps(data, indent=2)
            
            # Check if file exists
            try:
                existing = self.repo.get_contents(file_path, ref=self.branch)
                self.repo.update_file(
                    file_path,
                    commit_message,
                    file_content,
                    existing.sha,
                    branch=self.branch
                )
            except:
                # File doesn't exist, create it
                self.repo.create_file(
                    file_path,
                    commit_message,
                    file_content,
                    branch=self.branch
                )
            
            logger.info(f'Successfully wrote {file_path}')
            return True
        except Exception as e:
            logger.error(f'Failed to write {file_path}: {str(e)}')
            return False
