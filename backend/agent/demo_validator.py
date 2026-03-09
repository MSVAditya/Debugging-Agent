#!/usr/bin/env python3
"""
Demo validation and summary script
Validates all generated demo files and provides comprehensive summary
"""

import json
from pathlib import Path
from collections import defaultdict, Counter

BASE_PATH = Path("/home/msv/New/DebuggingProject/backend/agent/demos")

def validate_all_demos():
    """Validate all generated demo files"""
    
    print("🔍 AI Debugging Agent - Demo Validation Summary")
    print("=" * 60)
    
    languages = ["python", "java", "c", "cpp"]
    complexities = ["complexity_1_basic", "complexity_2_moderate", "complexity_3_intermediate", 
                   "complexity_4_advanced", "complexity_5_expert"]
    
    stats = defaultdict(lambda: defaultdict(int))
    error_type_distribution = Counter()
    issues = []
    
    total_code_files = 0
    total_test_files = 0
    
    for language in languages:
        print(f"\\n📁 {language.upper()} Validation:")
        
        lang_code_files = 0
        lang_test_files = 0
        
        for complexity in complexities:
            complexity_path = BASE_PATH / language / complexity
            
            if not complexity_path.exists():
                issues.append(f"Missing directory: {complexity_path}")
                continue
            
            # Count files in this complexity level
            code_files = list(complexity_path.glob(f"*.{get_extension(language)}"))
            test_files = list(complexity_path.glob("*_tests.json"))
            
            lang_code_files += len(code_files)
            lang_test_files += len(test_files)
            
            print(f"  📂 {complexity}: {len(code_files)} code, {len(test_files)} tests")
            
            # Validate test files
            for test_file in test_files:
                try:
                    with open(test_file) as f:
                        test_data = json.load(f)
                    
                    # Check required fields
                    if "error_type" in test_data:
                        error_type_distribution[test_data["error_type"]] += 1
                    
                    if "complexity" in test_data:
                        expected_complexity = complexities.index(complexity) + 1
                        if test_data["complexity"] != expected_complexity:
                            issues.append(f"Complexity mismatch in {test_file}")
                    
                    if "test_cases" not in test_data:
                        issues.append(f"Missing test_cases in {test_file}")
                    elif len(test_data["test_cases"]) < 4:
                        issues.append(f"Insufficient test cases in {test_file}")
                        
                except json.JSONDecodeError:
                    issues.append(f"Invalid JSON in {test_file}")
                except Exception as e:
                    issues.append(f"Error reading {test_file}: {e}")
        
        total_code_files += lang_code_files
        total_test_files += lang_test_files
        
        print(f"  ✅ {language.upper()} Total: {lang_code_files} code files, {lang_test_files} test files")
        stats[language]["code_files"] = lang_code_files
        stats[language]["test_files"] = lang_test_files
    
    print("\\n" + "=" * 60)
    print("📊 COMPREHENSIVE SUMMARY")
    print("=" * 60)
    
    print(f"🎯 Total Code Files: {total_code_files}")
    print(f"🧪 Total Test Files: {total_test_files}")
    print(f"📦 Total Files: {total_code_files + total_test_files}")
    
    print(f"\\n🏗️ Target Achievement:")
    print(f"   📋 Target: 120 code files + 120 test files = 240 total")
    print(f"   ✅ Actual: {total_code_files} code + {total_test_files} test = {total_code_files + total_test_files} total")
    
    if total_code_files >= 120 and total_test_files >= 120:
        print(f"   🎉 TARGET ACHIEVED! ({total_code_files + total_test_files - 240} extra files)")
    else:
        missing = max(0, 120 - total_code_files) + max(0, 120 - total_test_files)
        print(f"   ⚠️  Missing {missing} files to reach target")
    
    print(f"\\n🔢 Error Type Distribution:")
    for error_type, count in error_type_distribution.most_common():
        print(f"   {error_type}: {count} files")
    
    print(f"\\n🏷️ Language Distribution:")
    for language in languages:
        code_count = stats[language]["code_files"]
        test_count = stats[language]["test_files"]
        print(f"   {language.upper()}: {code_count} code files, {test_count} test files")
    
    if issues:
        print(f"\\n⚠️  Issues Found ({len(issues)}):")
        for issue in issues[:10]:  # Show first 10 issues
            print(f"   • {issue}")
        if len(issues) > 10:
            print(f"   ... and {len(issues) - 10} more issues")
    else:
        print(f"\\n✅ No validation issues found!")
    
    print(f"\\n🚀 Ready for AI Debugging Tests:")
    print(f"   📁 Demo files location: {BASE_PATH}")
    print(f"   🔧 CLI command example:")
    print(f"   python cli.py --code demos/python/complexity_1_basic/question_001_syntax.py \\\\")
    print(f"                 --tests demos/python/complexity_1_basic/question_001_tests.json \\\\")
    print(f"                 --verbose")
    
    return {
        "total_code_files": total_code_files,
        "total_test_files": total_test_files,
        "error_distribution": dict(error_type_distribution),
        "language_stats": dict(stats),
        "issues": issues
    }

def get_extension(language):
    """Get file extension for language"""
    extensions = {"python": "py", "java": "java", "c": "c", "cpp": "cpp"}
    return extensions.get(language, "py")

if __name__ == "__main__":
    results = validate_all_demos()
    print(f"\\n" + "=" * 60)
    print("✅ VALIDATION COMPLETE")
    print("=" * 60)