#!/usr/bin/env python
"""
TCMS 数据初始化脚本
用于初始化系统的基本数据
"""

import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tcms.settings')
django.setup()

from django.contrib.auth.models import Permission, Group
from apps.accounts.models import Role, User
from apps.organization.models import Department, Position, JobTitle
from apps.training.models import CourseCategory
from apps.competency.models import Competency


def create_permissions():
    """创建自定义权限"""
    print("创建权限...")
    # Django会自动创建模型权限


def create_roles():
    """创建系统角色"""
    print("创建角色...")
    
    roles_data = [
        {
            'name': '系统管理员',
            'code': 'SYSTEM_ADMIN',
            'description': '系统最高权限管理员',
            'is_system': True
        },
        {
            'name': 'HR经理',
            'code': 'HR_MANAGER',
            'description': '人力资源部门经理',
            'is_system': True
        },
        {
            'name': '培训经理',
            'code': 'TRAINING_MANAGER',
            'description': '培训部门经理',
            'is_system': True
        },
        {
            'name': '部门经理',
            'code': 'DEPARTMENT_MANAGER',
            'description': '部门经理',
            'is_system': True
        },
        {
            'name': '讲师',
            'code': 'INSTRUCTOR',
            'description': '培训讲师',
            'is_system': True
        },
        {
            'name': '主管',
            'code': 'SUPERVISOR',
            'description': '部门主管',
            'is_system': True
        },
        {
            'name': '普通员工',
            'code': 'EMPLOYEE',
            'description': '普通员工',
            'is_system': True
        }
    ]
    
    for role_data in roles_data:
        role, created = Role.objects.get_or_create(
            code=role_data['code'],
            defaults=role_data
        )
        if created:
            print(f"  创建角色: {role.name}")
        else:
            print(f"  角色已存在: {role.name}")


def create_departments():
    """创建示例部门"""
    print("创建部门...")
    
    departments_data = [
        {'name': '总裁办', 'code': 'CEO_OFFICE', 'description': '总裁办公室'},
        {'name': '人力资源部', 'code': 'HR_DEPT', 'description': '人力资源管理部门'},
        {'name': '财务部', 'code': 'FINANCE_DEPT', 'description': '财务管理部门'},
        {'name': '生产部', 'code': 'PRODUCTION_DEPT', 'description': '生产管理部门'},
        {'name': '质量部', 'code': 'QUALITY_DEPT', 'description': '质量管理部门'},
        {'name': '技术部', 'code': 'TECH_DEPT', 'description': '技术研发部门'},
        {'name': '培训部', 'code': 'TRAINING_DEPT', 'description': '培训管理部门'},
        {'name': '安全环保部', 'code': 'SHE_DEPT', 'description': '安全环保部门'},
    ]
    
    for dept_data in departments_data:
        dept, created = Department.objects.get_or_create(
            code=dept_data['code'],
            defaults={
                'name': dept_data['name'],
                'description': dept_data['description'],
                'is_active': True
            }
        )
        if created:
            print(f"  创建部门: {dept.name}")
        else:
            print(f"  部门已存在: {dept.name}")


def create_positions():
    """创建示例岗位"""
    print("创建岗位...")
    
    # 获取部门
    hr_dept = Department.objects.get(code='HR_DEPT')
    tech_dept = Department.objects.get(code='TECH_DEPT')
    production_dept = Department.objects.get(code='PRODUCTION_DEPT')
    training_dept = Department.objects.get(code='TRAINING_DEPT')
    
    positions_data = [
        # 人力资源部
        {'name': 'HR经理', 'code': 'HR_MANAGER', 'department': hr_dept, 'level': 3},
        {'name': 'HR专员', 'code': 'HR_SPECIALIST', 'department': hr_dept, 'level': 2},
        {'name': 'HR助理', 'code': 'HR_ASSISTANT', 'department': hr_dept, 'level': 1},
        
        # 技术部
        {'name': '技术总监', 'code': 'TECH_DIRECTOR', 'department': tech_dept, 'level': 4},
        {'name': '高级工程师', 'code': 'SENIOR_ENGINEER', 'department': tech_dept, 'level': 3},
        {'name': '软件工程师', 'code': 'SOFTWARE_ENGINEER', 'department': tech_dept, 'level': 2},
        {'name': '初级工程师', 'code': 'JUNIOR_ENGINEER', 'department': tech_dept, 'level': 1},
        
        # 生产部
        {'name': '生产经理', 'code': 'PRODUCTION_MANAGER', 'department': production_dept, 'level': 3},
        {'name': '生产主管', 'code': 'PRODUCTION_SUPERVISOR', 'department': production_dept, 'level': 2},
        {'name': '生产操作员', 'code': 'PRODUCTION_OPERATOR', 'department': production_dept, 'level': 1},
        
        # 培训部
        {'name': '培训经理', 'code': 'TRAINING_MANAGER', 'department': training_dept, 'level': 3},
        {'name': '培训讲师', 'code': 'TRAINING_INSTRUCTOR', 'department': training_dept, 'level': 2},
        {'name': '培训专员', 'code': 'TRAINING_SPECIALIST', 'department': training_dept, 'level': 2},
    ]
    
    for pos_data in positions_data:
        position, created = Position.objects.get_or_create(
            code=pos_data['code'],
            defaults={
                'name': pos_data['name'],
                'department': pos_data['department'],
                'level': pos_data['level'],
                'is_active': True
            }
        )
        if created:
            print(f"  创建岗位: {position.name}")
        else:
            print(f"  岗位已存在: {position.name}")


def create_job_titles():
    """创建职级"""
    print("创建职级...")
    
    job_titles_data = [
        {'name': '初级员工', 'code': 'JUNIOR_STAFF', 'level': 1},
        {'name': '中级员工', 'code': 'MID_STAFF', 'level': 2},
        {'name': '高级员工', 'code': 'SENIOR_STAFF', 'level': 3},
        {'name': '主管', 'code': 'SUPERVISOR', 'level': 4},
        {'name': '经理', 'code': 'MANAGER', 'level': 5},
        {'name': '总监', 'code': 'DIRECTOR', 'level': 6},
        {'name': '副总裁', 'code': 'VP', 'level': 7},
        {'name': '总裁', 'code': 'PRESIDENT', 'level': 8},
    ]
    
    for title_data in job_titles_data:
        job_title, created = JobTitle.objects.get_or_create(
            code=title_data['code'],
            defaults={
                'name': title_data['name'],
                'level': title_data['level'],
                'is_active': True
            }
        )
        if created:
            print(f"  创建职级: {job_title.name}")
        else:
            print(f"  职级已存在: {job_title.name}")


def create_course_categories():
    """创建课程分类"""
    print("创建课程分类...")
    
    categories_data = [
        {'name': '安全培训', 'code': 'SAFETY_TRAINING'},
        {'name': '技能培训', 'code': 'SKILL_TRAINING'},
        {'name': '质量培训', 'code': 'QUALITY_TRAINING'},
        {'name': '管理培训', 'code': 'MANAGEMENT_TRAINING'},
        {'name': '新员工培训', 'code': 'NEW_EMPLOYEE_TRAINING'},
        {'name': '法规培训', 'code': 'REGULATORY_TRAINING'},
    ]
    
    for cat_data in categories_data:
        category, created = CourseCategory.objects.get_or_create(
            code=cat_data['code'],
            defaults={
                'name': cat_data['name'],
                'is_active': True
            }
        )
        if created:
            print(f"  创建课程分类: {category.name}")
        else:
            print(f"  课程分类已存在: {category.name}")


def create_competencies():
    """创建能力"""
    print("创建能力...")
    
    competencies_data = [
        {'name': '安全生产能力', 'code': 'SAFETY_COMPETENCY', 'category': '安全'},
        {'name': '设备操作能力', 'code': 'EQUIPMENT_OPERATION', 'category': '技能'},
        {'name': '质量控制能力', 'code': 'QUALITY_CONTROL', 'category': '质量'},
        {'name': '团队协作能力', 'code': 'TEAMWORK', 'category': '软技能'},
        {'name': '问题解决能力', 'code': 'PROBLEM_SOLVING', 'category': '软技能'},
        {'name': '沟通能力', 'code': 'COMMUNICATION', 'category': '软技能'},
        {'name': '领导能力', 'code': 'LEADERSHIP', 'category': '管理'},
        {'name': '创新能力', 'code': 'INNOVATION', 'category': '软技能'},
    ]
    
    for comp_data in competencies_data:
        competency, created = Competency.objects.get_or_create(
            code=comp_data['code'],
            defaults={
                'name': comp_data['name'],
                'category': comp_data['category'],
                'is_active': True
            }
        )
        if created:
            print(f"  创建能力: {competency.name}")
        else:
            print(f"  能力已存在: {competency.name}")


def create_admin_user():
    """创建管理员用户"""
    print("创建管理员用户...")
    
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123',
            first_name='系统',
            last_name='管理员',
            is_approved=True
        )
        print(f"  创建管理员用户: {admin.username}")
        
        # 分配系统管理员角色
        admin_role = Role.objects.get(code='SYSTEM_ADMIN')
        admin.roles.add(admin_role)
        print(f"  分配角色: {admin_role.name}")
    else:
        print("  管理员用户已存在")


def main():
    """主函数"""
    print("=" * 50)
    print("TCMS 数据初始化")
    print("=" * 50)
    
    try:
        create_permissions()
        create_roles()
        create_departments()
        create_positions()
        create_job_titles()
        create_course_categories()
        create_competencies()
        create_admin_user()
        
        print("=" * 50)
        print("数据初始化完成！")
        print("=" * 50)
        print("\n管理员账号:")
        print("  用户名: admin")
        print("  密码: admin123")
        print("\n请登录后及时修改密码！")
        
    except Exception as e:
        print(f"初始化失败: {str(e)}")
        raise


if __name__ == '__main__':
    main()
