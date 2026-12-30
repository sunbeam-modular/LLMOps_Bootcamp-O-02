pipeline {
    agent any

    // define the list of parameters
    parameters {
        choice(name: 'ENV', choices:['dev', 'staging', 'prod'], description: 'Environment name')
        booleanParam(name: 'DEPLOY', defaultValue: false, description: 'Whether to deploy the application')
        string(name: 'NOTE', defaultValue: '', description: 'Release notes')
    }

    stages {
        stage('Print Info') {
            steps {
                echo "environment selected: ${params.ENV}"
                echo "deploy the application: ${params.DEPLOY}"
                echo "release notes: ${params.NOTE}"
            }
        }
        
        stage('Deploy app') {
            // execute this step only when the DEPLOY value is true
            when { expression { params.DEPLOY }}

            steps {
                echo "application is getting deployed"
            }
        }
    }
}