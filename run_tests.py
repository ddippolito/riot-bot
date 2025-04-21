#!/usr/bin/env python
import unittest
import asyncio
import sys
import os

# Custom test loader that supports async tests
class AsyncTestLoader(unittest.TestLoader):
    def loadTestsFromTestCase(self, testCaseClass):
        """Return a suite of all test cases in the given test case class"""
        testCaseNames = self.getTestCaseNames(testCaseClass)
        
        # For each test method that's async, wrap it with an async runner
        for name in testCaseNames:
            method = getattr(testCaseClass, name)
            if asyncio.iscoroutinefunction(method):
                # Replace the async method with a wrapper that runs it in the event loop
                setattr(testCaseClass, name, self._async_wrapper(method))
        
        return super().loadTestsFromTestCase(testCaseClass)
    
    def _async_wrapper(self, method):
        """Wrapper for async test methods to run in the event loop"""
        def wrapper(*args, **kwargs):
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(method(*args, **kwargs))
            finally:
                loop.close()
        return wrapper

if __name__ == "__main__":
    # Discover and run all tests
    test_dir = os.path.join(os.path.dirname(__file__), 'tests')
    test_suite = AsyncTestLoader().discover(test_dir, pattern='test_*.py')
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(not result.wasSuccessful())