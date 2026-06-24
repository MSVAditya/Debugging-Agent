"""
Multi-Language Docker Sandbox
Supports secure execution of Python, Java, C, and C++ code in isolated Docker containers
"""

import time
import logging
import base64
import re
from typing import Optional, Dict, Any, Union
from enum import Enum
from dataclasses import dataclass

import docker
from docker.errors import DockerException

logger = logging.getLogger(__name__)

class Language(Enum):
    """Supported programming languages"""
    PYTHON = "python"
    JAVA = "java" 
    C = "c"
    CPP = "cpp"

@dataclass
class SandboxResult:
    """Result of code execution in sandbox"""
    success: bool
    output: str
    error: str
    exit_code: int
    execution_time: float
    memory_used: int
    container_id: Optional[str] = None
    language: Optional[str] = None

class SandboxError(Exception):
    """Custom exception for sandbox-related errors"""
    pass

class MultiLanguageDockerSandbox:
    """
    Multi-language Docker sandbox for secure code execution
    Supports Python, Java, C, and C++ with enterprise-grade security
    """
    
    # Docker image mappings for each language
    LANGUAGE_IMAGES = {
        Language.PYTHON: "agentic-debugger-python-sandbox:latest",
        Language.JAVA: "agentic-debugger-java-sandbox:latest", 
        Language.C: "agentic-debugger-cpp-sandbox:latest",
        Language.CPP: "agentic-debugger-cpp-sandbox:latest"
    }
    
    def __init__(self, timeout: int = 60, memory_limit: str = "512m", cpu_limit: float = 1.5):
        """
        Initialize multi-language sandbox
        
        Args:
            timeout: Maximum execution time in seconds
            memory_limit: Memory limit (e.g., "512m", "1g")
            cpu_limit: CPU limit as fraction of CPU (e.g., 1.5 = 1.5 cores)
        """
        self.timeout = timeout
        self.memory_limit = memory_limit
        self.cpu_limit = cpu_limit
        
        try:
            self.client = docker.from_env()
            logger.info("Multi-language Docker sandbox initialized")
        except DockerException as e:
            raise SandboxError(f"Docker daemon not accessible: {e}")
    
    def execute_code(
        self, 
        code: str, 
        language: Union[Language, str],
        input_data: Optional[str] = None,
        filename: Optional[str] = None
    ) -> SandboxResult:
        """
        Execute code in the appropriate language sandbox
        
        Args:
            code: Source code to execute
            language: Programming language (Language enum or string)
            input_data: Optional input data for the program
            filename: Optional custom filename
            
        Returns:
            SandboxResult with execution details
        """
        # Convert string to Language enum if needed
        if isinstance(language, str):
            try:
                language = Language(language.lower())
            except ValueError:
                raise SandboxError(f"Unsupported language: {language}")
        
        logger.info(f"Executing {language.value} code")
        
        # Route to appropriate execution method
        if language == Language.PYTHON:
            return self._execute_python(code, input_data)
        elif language == Language.JAVA:
            return self._execute_java(code, input_data, filename)
        elif language == Language.C:
            return self._execute_c(code, input_data, filename)
        elif language == Language.CPP:
            return self._execute_cpp(code, input_data, filename)
        else:
            raise SandboxError(f"Unsupported language: {language.value}")
    
    def _execute_python(self, code: str, input_data: Optional[str] = None) -> SandboxResult:
        """Execute Python code in sandbox.
        
        When input_data is provided, pipes it into stdin via shell so that
        ``input()`` calls can read from it.
        """
        if input_data:
            # Base64-encode both code and input to avoid shell-escaping issues.
            code_b64 = base64.b64encode(code.encode('utf-8')).decode('ascii')
            input_b64 = base64.b64encode(input_data.encode('utf-8')).decode('ascii')
            # printf decodes the input and pipes it into python3 which decodes
            # and exec()s the user code.
            shell_script = (
                f"echo '{input_b64}' | base64 -d | "
                f"python3 -c \"import base64,sys; exec(base64.b64decode('{code_b64}').decode())\""
            )
            command = ["bash", "-c", shell_script]
        else:
            command = ["python3", "-c", code]
        return self._execute_in_container(Language.PYTHON, code, command, input_data)
    
    def _execute_java(
        self, 
        code: str, 
        input_data: Optional[str] = None,
        filename: Optional[str] = None
    ) -> SandboxResult:
        """Execute Java code in sandbox with compilation"""
        # Extract class name from code or use filename
        class_name = self._extract_java_class_name(code, filename)
        java_filename = f"{class_name}.java"
        
        # Combined compilation and execution script
        compile_and_run_script = self._create_java_script(code, java_filename, class_name, input_data)
        
        return self._execute_compiled_language_single_container(
            language=Language.JAVA,
            code=code,
            script=compile_and_run_script,
            input_data=input_data
        )
    
    def _execute_c(
        self, 
        code: str, 
        input_data: Optional[str] = None,
        filename: Optional[str] = None
    ) -> SandboxResult:
        """Execute C code in sandbox with compilation"""
        c_filename = filename or "program.c"
        executable = "program"
        
        # Combined compilation and execution script
        compile_and_run_script = self._create_c_script(code, c_filename, executable, input_data)
        
        return self._execute_compiled_language_single_container(
            language=Language.C,
            code=code,
            script=compile_and_run_script,
            input_data=input_data
        )
    
    def _execute_cpp(
        self, 
        code: str, 
        input_data: Optional[str] = None,
        filename: Optional[str] = None
    ) -> SandboxResult:
        """Execute C++ code in sandbox with compilation"""
        cpp_filename = filename or "program.cpp"
        executable = "program"
        
        # Combined compilation and execution script
        compile_and_run_script = self._create_cpp_script(code, cpp_filename, executable, input_data)
        
        return self._execute_compiled_language_single_container(
            language=Language.CPP,
            code=code,
            script=compile_and_run_script,
            input_data=input_data
        )
    
    def _execute_in_container(
        self,
        language: Language,
        code: str,
        command: list,
        input_data: Optional[str] = None
    ) -> SandboxResult:
        """Execute code directly in container (for interpreted languages like Python)"""
        start_time = time.time()
        container = None
        container_id = None
        
        try:
            image_name = self.LANGUAGE_IMAGES[language]
            
            # Prepare container config
            container_config = self._get_container_config(image_name, command, input_data)
            
            # Run container
            logger.info(f"Executing {language.value} code in container")
            container = self.client.containers.run(**container_config)
            container_id = container.id
            
            # Wait for container to complete
            try:
                exit_status = container.wait(timeout=self.timeout)
                exit_code = exit_status['StatusCode']
            except Exception as e:
                logger.warning(f"Container execution timeout or error: {e}")
                self._cleanup_container(container)
                return SandboxResult(
                    success=False,
                    output="",
                    error=f"Execution timeout after {self.timeout} seconds",
                    exit_code=-1,
                    execution_time=time.time() - start_time,
                    memory_used=0,
                    container_id=container_id,
                    language=language.value
                )
            
            # Get output and logs
            output = self._get_container_output(container)
            error_output = self._get_container_errors(container)
            
            # Get resource usage statistics
            memory_used = self._get_memory_usage(container)
            
            execution_time = time.time() - start_time
            success = (exit_code == 0)
            
            return SandboxResult(
                success=success,
                output=output,
                error=error_output,
                exit_code=exit_code,
                execution_time=execution_time,
                memory_used=memory_used,
                container_id=container_id,
                language=language.value
            )
            
        except Exception as e:
            logger.error(f"Error executing {language.value} code: {e}")
            return SandboxResult(
                success=False,
                output="",
                error=f"Container execution error: {str(e)}",
                exit_code=-1,
                execution_time=time.time() - start_time,
                memory_used=0,
                container_id=container_id,
                language=language.value
            )
        
        finally:
            if container:
                self._cleanup_container(container)

    def _execute_compiled_language_single_container(
        self,
        language: Language,
        code: str,
        script: str,
        input_data: Optional[str] = None
    ) -> SandboxResult:
        """Execute compiled languages in single container with compile + run script"""
        start_time = time.time()
        container = None
        container_id = None
        
        try:
            image_name = self.LANGUAGE_IMAGES[language]
            
            # Prepare container config with combined script
            container_config = self._get_compiled_container_config(
                image_name, 
                ["bash", "-c", script], 
                input_data
            )
            
            # Run container
            logger.info(f"Compiling and executing {language.value} code in container")
            container = self.client.containers.run(**container_config)
            container_id = container.id
            
            # Wait for completion
            try:
                exit_status = container.wait(timeout=self.timeout)
                exit_code = exit_status['StatusCode']
            except Exception as e:
                logger.warning(f"Container execution timeout or error: {e}")
                self._cleanup_container(container)
                return SandboxResult(
                    success=False,
                    output="",
                    error=f"Execution timeout after {self.timeout} seconds",
                    exit_code=-1,
                    execution_time=time.time() - start_time,
                    memory_used=0,
                    container_id=container_id,
                    language=language.value
                )
            
            # Get output and logs
            output = self._get_container_output(container)
            error_output = self._get_container_errors(container)
            
            # Get resource usage
            memory_used = self._get_memory_usage(container)
            execution_time = time.time() - start_time
            success = (exit_code == 0)
            
            return SandboxResult(
                success=success,
                output=output,
                error=error_output,
                exit_code=exit_code,
                execution_time=execution_time,
                memory_used=memory_used,
                container_id=container_id,
                language=language.value
            )
            
        except Exception as e:
            logger.error(f"Error executing {language.value} code: {e}")
            return SandboxResult(
                success=False,
                output="",
                error=f"Container execution error: {str(e)}",
                exit_code=-1,
                execution_time=time.time() - start_time,
                memory_used=0,
                container_id=container_id,
                language=language.value
            )
        
        finally:
            if container:
                self._cleanup_container(container)
    
    def _create_java_script(self, code: str, filename: str, class_name: str, input_data: Optional[str] = None) -> str:
        """Create combined Java compilation and execution script"""
        encoded_code = base64.b64encode(code.encode('utf-8')).decode('ascii')
        
        # Build the run command — pipe stdin if input_data is provided
        if input_data:
            input_b64 = base64.b64encode(input_data.encode('utf-8')).decode('ascii')
            run_cmd = f"echo '{input_b64}' | base64 -d | java {class_name}"
        else:
            run_cmd = f"java {class_name}"
        
        return f"""
set -e
echo "=== Java Compilation and Execution ==="
cd /tmp
mkdir -p code
cd code

echo "=== Creating Java source file ==="
echo '{encoded_code}' | base64 -d > '{filename}'
echo "Java file created: {filename}"
ls -la

echo "=== Compiling Java ==="
javac '{filename}'
echo "Compilation completed"
ls -la

echo "=== Running Java ==="
{run_cmd}
"""

    def _create_c_script(self, code: str, filename: str, executable: str, input_data: Optional[str] = None) -> str:
        """Create combined C compilation and execution script"""
        encoded_code = base64.b64encode(code.encode('utf-8')).decode('ascii')
        
        # Build the run command — pipe stdin if input_data is provided
        if input_data:
            input_b64 = base64.b64encode(input_data.encode('utf-8')).decode('ascii')
            run_cmd = f"echo '{input_b64}' | base64 -d | ./{executable}"
        else:
            run_cmd = f"./{executable}"
        
        return f"""
set -e
echo "=== C Compilation and Execution ==="
cd /tmp
mkdir -p code
cd code

echo "=== Creating C source file ==="
echo '{encoded_code}' | base64 -d > '{filename}'
echo "C file created: {filename}"
ls -la

echo "=== Compiling C ==="
gcc '{filename}' -o '{executable}' -std=c11 -Wall -Wextra
echo "Compilation completed"
chmod +x '{executable}'
ls -la

echo "=== Running C program ==="
{run_cmd}
"""

    def _create_cpp_script(self, code: str, filename: str, executable: str, input_data: Optional[str] = None) -> str:
        """Create combined C++ compilation and execution script"""
        encoded_code = base64.b64encode(code.encode('utf-8')).decode('ascii')
        
        # Build the run command — pipe stdin if input_data is provided
        if input_data:
            input_b64 = base64.b64encode(input_data.encode('utf-8')).decode('ascii')
            run_cmd = f"echo '{input_b64}' | base64 -d | ./{executable}"
        else:
            run_cmd = f"./{executable}"
        
        return f"""
set -e
echo "=== C++ Compilation and Execution ==="
cd /tmp
mkdir -p code
cd code

echo "=== Creating C++ source file ==="
echo '{encoded_code}' | base64 -d > '{filename}'
echo "C++ file created: {filename}"
ls -la

echo "=== Compiling C++ ==="
g++ '{filename}' -o '{executable}' -std=c++17 -Wall -Wextra
echo "Compilation completed"
chmod +x '{executable}'
ls -la

echo "=== Running C++ program ==="
{run_cmd}
"""
    
    def _extract_java_class_name(self, code: str, filename: Optional[str] = None) -> str:
        """Extract main class name from Java code"""
        if filename and filename.endswith('.java'):
            return filename[:-5]
        
        # Look for public class declaration
        class_match = re.search(r'public\s+class\s+(\w+)', code)
        if class_match:
            return class_match.group(1)
        
        # Look for any class declaration
        class_match = re.search(r'class\s+(\w+)', code)
        if class_match:
            return class_match.group(1)
        
        # Default class name
        return "Main"
    
    def _get_container_config(self, image_name: str, command: list, input_data: Optional[str] = None) -> Dict[str, Any]:
        """Generate Docker container configuration"""
        config = {
            'image': image_name,
            'command': command,
            'detach': True,
            'remove': False,  # We'll remove manually for cleanup
            'mem_limit': self.memory_limit,
            'cpu_period': 100000,  # 100ms
            'cpu_quota': int(100000 * self.cpu_limit),  # CPU limit
            'network_mode': 'none',  # No network access
            'read_only': True,  # Read-only filesystem
            'security_opt': [
                'no-new-privileges:true'
            ],
            'cap_drop': ['ALL'],  # Drop all capabilities
            'cap_add': ['CHOWN', 'SETUID', 'SETGID'],  # Minimal required caps
            'tmpfs': {
                '/tmp': 'rw,noexec,nosuid,size=100m',
                '/sandbox/code': 'rw,size=50m',
                '/sandbox/output': 'rw,noexec,nosuid,size=50m'
            },
            'working_dir': '/sandbox',
            'user': '0',  # Run as root for file creation
            'environment': [
                'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
            ]
        }
        
        # Add stdin if provided
        if input_data:
            config['stdin_open'] = True
            config['tty'] = False
        
        return config
    
    def _get_compiled_container_config(self, image_name: str, command: list, input_data: Optional[str] = None) -> Dict[str, Any]:
        """Generate Docker container configuration for compiled languages (allows execution)"""
        config = {
            'image': image_name,
            'command': command,
            'detach': True,
            'remove': False,  # We'll remove manually for cleanup
            'mem_limit': self.memory_limit,
            'cpu_period': 100000,  # 100ms
            'cpu_quota': int(100000 * self.cpu_limit),  # CPU limit
            'network_mode': 'none',  # No network access
            'read_only': False,  # Allow writes for compilation
            'security_opt': [
                'no-new-privileges:true'
            ],
            'cap_drop': ['ALL'],  # Drop all capabilities
            'cap_add': ['CHOWN', 'SETUID', 'SETGID'],  # Minimal required caps
            'working_dir': '/sandbox',
            'user': '0',  # Run as root for file creation and execution
            'environment': [
                'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
            ]
        }
        
        # Add stdin if provided
        if input_data:
            config['stdin_open'] = True
            config['tty'] = False
        
        return config
    
    def _get_container_output(self, container) -> str:
        """Get container stdout"""
        try:
            return container.logs(stdout=True, stderr=False).decode('utf-8')
        except Exception as e:
            logger.warning(f"Failed to get container output: {e}")
            return ""
    
    def _get_container_errors(self, container) -> str:
        """Get container stderr"""
        try:
            return container.logs(stdout=False, stderr=True).decode('utf-8')
        except Exception as e:
            logger.warning(f"Failed to get container errors: {e}")
            return ""
    
    def _get_memory_usage(self, container) -> int:
        """Get container memory usage in bytes"""
        try:
            stats = container.stats(stream=False)
            return stats['memory_stats'].get('usage', 0)
        except Exception as e:
            logger.warning(f"Failed to get memory usage: {e}")
            return 0
    
    def _cleanup_container(self, container):
        """Clean up container resources"""
        try:
            container.stop()
            container.remove()
            logger.debug(f"Container {container.id[:12]} cleaned up")
        except Exception as e:
            logger.warning(f"Error cleaning up container: {e}")