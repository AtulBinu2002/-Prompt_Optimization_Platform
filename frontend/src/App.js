import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import axios from 'axios';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Textarea } from './components/ui/textarea';
import { Badge } from './components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Progress } from './components/ui/progress';
import { Alert, AlertDescription } from './components/ui/alert';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Label } from './components/ui/label';
import { toast, Toaster } from 'sonner';
import { 
  BarChart3, 
  Brain, 
  Zap, 
  TrendingUp, 
  Clock, 
  DollarSign, 
  Search, 
  Plus, 
  Play, 
  Users, 
  FileText,
  Target,
  Settings,
  ChevronRight,
  Sparkles,
  Activity,
  Award,
  Cpu,
  Database,
  Star,
  Trophy,
  CheckCircle
} from 'lucide-react';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Template Library Component
const TemplateLibrary = () => {
  const [templates, setTemplates] = useState([]);
  const [filteredTemplates, setFilteredTemplates] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [showOptimizedOnly, setShowOptimizedOnly] = useState(false);
  const [loading, setLoading] = useState(true);
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [newTemplate, setNewTemplate] = useState({
    name: '',
    content: '',
    category: '',
    tags: ''
  });

  useEffect(() => {
    fetchTemplates();
  }, []);

  useEffect(() => {
    filterTemplates();
  }, [templates, searchTerm, selectedCategory, showOptimizedOnly]);

  const fetchTemplates = async () => {
    try {
      const response = await axios.get(`${API}/templates`);
      setTemplates(response.data);
    } catch (error) {
      toast.error('Failed to fetch templates');
    }
    setLoading(false);
  };

  const filterTemplates = () => {
    let filtered = templates;

    if (selectedCategory !== 'all') {
      filtered = filtered.filter(template => template.category === selectedCategory);
    }

    if (showOptimizedOnly) {
      filtered = filtered.filter(template => template.is_optimized);
    }

    if (searchTerm) {
      filtered = filtered.filter(template =>
        template.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        template.content.toLowerCase().includes(searchTerm.toLowerCase()) ||
        template.tags.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    setFilteredTemplates(filtered);
  };

  const createTemplate = async () => {
    try {
      await axios.post(`${API}/templates`, newTemplate);
      setIsCreateDialogOpen(false);
      setNewTemplate({ name: '', content: '', category: '', tags: '' });
      fetchTemplates();
      toast.success('Template created successfully!');
    } catch (error) {
      toast.error('Failed to create template');
    }
  };

  const categories = [...new Set(templates.map(t => t.category))];

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Template Library</h1>
          <p className="text-gray-600 mt-1">Manage and organize your prompt templates</p>
        </div>
        <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
          <DialogTrigger asChild>
            <Button className="bg-gradient-to-r from-blue-500 to-purple-500 hover:from-blue-600 hover:to-purple-600">
              <Plus className="w-4 h-4 mr-2" />
              Create Template
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-[600px]">
            <DialogHeader>
              <DialogTitle>Create New Template</DialogTitle>
              <DialogDescription>
                Add a new prompt template to your library
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div>
                <Label htmlFor="name">Template Name</Label>
                <Input
                  id="name"
                  value={newTemplate.name}
                  onChange={(e) => setNewTemplate({...newTemplate, name: e.target.value})}
                  placeholder="Enter template name"
                />
              </div>
              <div>
                <Label htmlFor="category">Category</Label>
                <Input
                  id="category"
                  value={newTemplate.category}
                  onChange={(e) => setNewTemplate({...newTemplate, category: e.target.value})}
                  placeholder="e.g., Creative, Technical, Communication"
                />
              </div>
              <div>
                <Label htmlFor="tags">Tags (comma-separated)</Label>
                <Input
                  id="tags"
                  value={newTemplate.tags}
                  onChange={(e) => setNewTemplate({...newTemplate, tags: e.target.value})}
                  placeholder="e.g., writing, creative, assistant"
                />
              </div>
              <div>
                <Label htmlFor="content">Template Content</Label>
                <Textarea
                  id="content"
                  value={newTemplate.content}
                  onChange={(e) => setNewTemplate({...newTemplate, content: e.target.value})}
                  placeholder="Enter your prompt template with {variables} for customization"
                  rows={6}
                />
              </div>
              <Button onClick={createTemplate} className="w-full">
                Create Template
              </Button>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {/* Search and Filter */}
      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
          <Input
            placeholder="Search templates..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-10"
          />
        </div>
        <Select value={selectedCategory} onValueChange={setSelectedCategory}>
          <SelectTrigger className="w-full sm:w-48">
            <SelectValue placeholder="Filter by category" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All Categories</SelectItem>
            {categories.map(category => (
              <SelectItem key={category} value={category}>{category}</SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Button 
          variant={showOptimizedOnly ? "default" : "outline"} 
          onClick={() => setShowOptimizedOnly(!showOptimizedOnly)}
          className="flex items-center gap-2"
        >
          <Star className="w-4 h-4" />
          Optimized Only
        </Button>
      </div>

      {/* Templates Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <Card key={i} className="animate-pulse">
              <CardHeader className="h-20 bg-gray-100"></CardHeader>
              <CardContent className="h-32 bg-gray-50"></CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredTemplates.map((template) => (
            <Card key={template.id} className={`hover:shadow-lg transition-all duration-300 border-l-4 ${
              template.is_optimized ? 'border-l-green-500 bg-green-50' : 'border-l-blue-500'
            }`}>
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle className="text-lg font-semibold text-gray-900 flex items-center gap-2">
                      {template.name}
                      {template.is_optimized && (
                        <Badge className="bg-green-500 text-white">
                          <Trophy className="w-3 h-3 mr-1" />
                          Optimized
                        </Badge>
                      )}
                    </CardTitle>
                    <div className="flex items-center gap-2 mt-2">
                      <Badge variant="outline">{template.category}</Badge>
                      {template.is_optimized && (
                        <Badge variant="secondary" className="text-green-700">
                          Score: {template.optimization_score.toFixed(1)}
                        </Badge>
                      )}
                    </div>
                  </div>
                  <FileText className="w-5 h-5 text-gray-400" />
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-600 line-clamp-3 mb-4">
                  {template.content}
                </p>
                <div className="flex flex-wrap gap-1 mb-4">
                  {template.tags.split(',').slice(0, 3).map((tag, index) => (
                    <Badge key={index} variant="secondary" className="text-xs">
                      {tag.trim()}
                    </Badge>
                  ))}
                </div>
                <div className="flex items-center justify-between text-xs text-gray-500">
                  <span>Usage: {template.usage_count}</span>
                  <span>{new Date(template.created_at).toLocaleDateString()}</span>
                </div>
                {template.model_used && (
                  <div className="mt-2">
                    <Badge variant="outline" className="text-xs">
                      <Cpu className="w-3 h-3 mr-1" />
                      {template.model_used}
                    </Badge>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};

// Enhanced Genetic Algorithm Component
const GeneticOptimizer = () => {
  const [basePrompt, setBasePrompt] = useState('');
  const [improvements, setImprovements] = useState('');
  const [populationSize, setPopulationSize] = useState(5);
  const [generations, setGenerations] = useState(3);
  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [selectedModel, setSelectedModel] = useState('gpt-4o');
  const [availableModels, setAvailableModels] = useState({});
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  useEffect(() => {
    fetchAvailableModels();
  }, []);

  const fetchAvailableModels = async () => {
    try {
      const response = await axios.get(`${API}/models`);
      setAvailableModels(response.data.models);
    } catch (error) {
      console.error('Failed to fetch models:', error);
    }
  };

  const generateVariations = async () => {
    if (!basePrompt.trim()) {
      toast.error('Please enter a base prompt');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/generate-variations`, {
        base_prompt: basePrompt,
        target_improvements: improvements.split(',').map(s => s.trim()).filter(s => s),
        population_size: populationSize,
        generations: generations,
        model_provider: selectedProvider,
        model_name: selectedModel
      });
      setResults(response.data);
      toast.success('Prompt variations generated successfully!');
    } catch (error) {
      toast.error('Failed to generate variations');
      console.error(error);
    }
    setLoading(false);
  };

  return (
    <div className="p-8 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">AI Optimizer</h1>
        <p className="text-gray-600 mt-1">Generate optimized prompt variations using genetic algorithms</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Section */}
        <Card className="hover:shadow-lg transition-all duration-300">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Brain className="w-5 h-5 mr-2 text-purple-500" />
              Configuration
            </CardTitle>
            <CardDescription>Set up your genetic algorithm parameters</CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div>
              <Label htmlFor="basePrompt">Base Prompt</Label>
              <Textarea
                id="basePrompt"
                value={basePrompt}
                onChange={(e) => setBasePrompt(e.target.value)}
                placeholder="Enter your base prompt to optimize..."
                rows={4}
                className="mt-1"
              />
            </div>

            <div>
              <Label htmlFor="improvements">Target Improvements (comma-separated)</Label>
              <Input
                id="improvements"
                value={improvements}
                onChange={(e) => setImprovements(e.target.value)}
                placeholder="clarity, specificity, examples, step-by-step"
                className="mt-1"
              />
            </div>

            {/* Model Selection */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="provider">Model Provider</Label>
                <Select value={selectedProvider} onValueChange={(value) => {
                  setSelectedProvider(value);
                  if (availableModels[value] && availableModels[value].length > 0) {
                    setSelectedModel(availableModels[value][0]);
                  }
                }}>
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select provider" />
                  </SelectTrigger>
                  <SelectContent>
                    {Object.keys(availableModels).map(provider => (
                      <SelectItem key={provider} value={provider}>
                        {provider.charAt(0).toUpperCase() + provider.slice(1)}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label htmlFor="model">Model</Label>
                <Select value={selectedModel} onValueChange={setSelectedModel}>
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select model" />
                  </SelectTrigger>
                  <SelectContent>
                    {(availableModels[selectedProvider] || []).map(model => (
                      <SelectItem key={model} value={model}>{model}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="populationSize">Population Size</Label>
                <Input
                  id="populationSize"
                  type="number"
                  value={populationSize}
                  onChange={(e) => setPopulationSize(parseInt(e.target.value) || 5)}
                  min="3"
                  max="20"
                  className="mt-1"
                />
              </div>
              <div>
                <Label htmlFor="generations">Generations</Label>
                <Input
                  id="generations"
                  type="number"
                  value={generations}
                  onChange={(e) => setGenerations(parseInt(e.target.value) || 3)}
                  min="1"
                  max="10"
                  className="mt-1"
                />
              </div>
            </div>

            <Button 
              onClick={generateVariations} 
              disabled={loading}
              className="w-full bg-gradient-to-r from-purple-500 to-blue-500 hover:from-purple-600 hover:to-blue-600"
            >
              {loading ? (
                <>
                  <Settings className="w-4 h-4 mr-2 animate-spin" />
                  Generating...
                </>
              ) : (
                <>
                  <Zap className="w-4 h-4 mr-2" />
                  Generate Variations
                </>
              )}
            </Button>
          </CardContent>
        </Card>

        {/* Results Section */}
        <Card className="hover:shadow-lg transition-all duration-300">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Target className="w-5 h-5 mr-2 text-green-500" />
              Generated Variations
            </CardTitle>
            <CardDescription>AI-optimized prompt variants with evaluation scores</CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-4">
                {[...Array(3)].map((_, i) => (
                  <div key={i} className="animate-pulse">
                    <div className="h-4 bg-gray-200 rounded mb-2"></div>
                    <div className="h-20 bg-gray-100 rounded"></div>
                  </div>
                ))}
              </div>
            ) : results ? (
              <div className="space-y-4">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className="bg-green-50 text-green-700">
                      <Clock className="w-3 h-3 mr-1" />
                      {results.execution_time?.toFixed(2)}s
                    </Badge>
                    <Badge variant="outline">
                      <Cpu className="w-3 h-3 mr-1" />
                      {results.model_used}
                    </Badge>
                  </div>
                  <Badge variant="outline">
                    {results.variations?.length} variations
                  </Badge>
                </div>
                
                {results.variations?.map((variation, index) => (
                  <Card key={index} className={`border-l-4 ${
                    index === 0 ? 'border-l-green-500 bg-green-50' : 
                    index === 1 ? 'border-l-blue-500 bg-blue-50' : 
                    'border-l-gray-300'
                  }`}>
                    <CardContent className="pt-4">
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <Badge variant="secondary">Rank #{variation.rank}</Badge>
                          <Badge className={`${
                            variation.evaluation_score >= 8 ? 'bg-green-500' :
                            variation.evaluation_score >= 6 ? 'bg-blue-500' :
                            'bg-orange-500'
                          } text-white`}>
                            Score: {variation.evaluation_score}
                          </Badge>
                          {index === 0 && (
                            <Badge className="bg-yellow-500 text-white">
                              <Award className="w-3 h-3 mr-1" />
                              Best
                            </Badge>
                          )}
                        </div>
                      </div>
                      
                      <p className="text-sm text-gray-700 mb-3">{variation.prompt}</p>
                      
                      <div className="flex items-center gap-4 text-xs text-gray-500">
                        <span>Heuristic: {variation.heuristic_score}</span>
                        <span>LLM: {variation.llm_score}</span>
                        <span>Combined: {variation.evaluation_score}</span>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            ) : (
              <div className="text-center py-12 text-gray-500">
                <Brain className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                <p>Configure parameters and generate variations to see results</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

// Enhanced A/B Testing Component
const ABTesting = () => {
  const [promptA, setPromptA] = useState('');
  const [promptB, setPromptB] = useState('');
  const [testName, setTestName] = useState('');
  const [selectedProvider, setSelectedProvider] = useState('openai');
  const [selectedModel, setSelectedModel] = useState('gpt-4o');
  const [availableModels, setAvailableModels] = useState({});
  const [loading, setLoading] = useState(false);
  const [tests, setTests] = useState([]);
  const [currentTest, setCurrentTest] = useState(null);

  useEffect(() => {
    fetchAvailableModels();
    fetchTests();
  }, []);

  const fetchAvailableModels = async () => {
    try {
      const response = await axios.get(`${API}/models`);
      setAvailableModels(response.data.models);
    } catch (error) {
      console.error('Failed to fetch models:', error);
    }
  };

  const fetchTests = async () => {
    try {
      const response = await axios.get(`${API}/ab-tests`);
      setTests(response.data);
    } catch (error) {
      toast.error('Failed to fetch A/B tests');
    }
  };

  const runABTest = async () => {
    if (!promptA.trim() || !promptB.trim() || !testName.trim()) {
      toast.error('Please fill in all fields');
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/ab-test`, {
        test_name: testName,
        prompt_a: promptA,
        prompt_b: promptB,
        model_provider: selectedProvider,
        model_name: selectedModel
      });
      setCurrentTest(response.data);
      fetchTests();
      toast.success('A/B test completed successfully!');
    } catch (error) {
      toast.error('Failed to run A/B test');
      console.error(error);
    }
    setLoading(false);
  };

  return (
    <div className="p-8 space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">A/B Testing</h1>
        <p className="text-gray-600 mt-1">Compare prompt performance with statistical analysis</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Test Setup */}
        <div className="space-y-6">
          <Card className="hover:shadow-lg transition-all duration-300">
            <CardHeader>
              <CardTitle className="flex items-center">
                <Users className="w-5 h-5 mr-2 text-blue-500" />
                Test Setup
              </CardTitle>
              <CardDescription>Configure your A/B test parameters</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="testName">Test Name</Label>
                <Input
                  id="testName"
                  value={testName}
                  onChange={(e) => setTestName(e.target.value)}
                  placeholder="e.g., Creative vs Technical Writing"
                  className="mt-1"
                />
              </div>

              {/* Model Selection */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="provider">Model Provider</Label>
                  <Select value={selectedProvider} onValueChange={(value) => {
                    setSelectedProvider(value);
                    if (availableModels[value] && availableModels[value].length > 0) {
                      setSelectedModel(availableModels[value][0]);
                    }
                  }}>
                    <SelectTrigger className="mt-1">
                      <SelectValue placeholder="Select provider" />
                    </SelectTrigger>
                    <SelectContent>
                      {Object.keys(availableModels).map(provider => (
                        <SelectItem key={provider} value={provider}>
                          {provider.charAt(0).toUpperCase() + provider.slice(1)}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label htmlFor="model">Model</Label>
                  <Select value={selectedModel} onValueChange={setSelectedModel}>
                    <SelectTrigger className="mt-1">
                      <SelectValue placeholder="Select model" />
                    </SelectTrigger>
                    <SelectContent>
                      {(availableModels[selectedProvider] || []).map(model => (
                        <SelectItem key={model} value={model}>{model}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div>
                <Label htmlFor="promptA">Prompt A (Control)</Label>
                <Textarea
                  id="promptA"
                  value={promptA}
                  onChange={(e) => setPromptA(e.target.value)}
                  placeholder="Enter your control prompt..."
                  rows={4}
                  className="mt-1"
                />
              </div>

              <div>
                <Label htmlFor="promptB">Prompt B (Variant)</Label>
                <Textarea
                  id="promptB"
                  value={promptB}
                  onChange={(e) => setPromptB(e.target.value)}
                  placeholder="Enter your variant prompt..."
                  rows={4}
                  className="mt-1"
                />
              </div>

              <Button 
                onClick={runABTest} 
                disabled={loading}
                className="w-full bg-gradient-to-r from-blue-500 to-green-500 hover:from-blue-600 hover:to-green-600"
              >
                {loading ? (
                  <>
                    <Settings className="w-4 h-4 mr-2 animate-spin" />
                    Running Test...
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4 mr-2" />
                    Run A/B Test
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Current Test Results */}
        <div className="space-y-6">
          <Card className="hover:shadow-lg transition-all duration-300">
            <CardHeader>
              <CardTitle className="flex items-center">
                <BarChart3 className="w-5 h-5 mr-2 text-green-500" />
                Test Results
              </CardTitle>
              <CardDescription>Latest A/B test comparison results</CardDescription>
            </CardHeader>
            <CardContent>
              {loading ? (
                <div className="space-y-4">
                  <div className="animate-pulse">
                    <div className="h-4 bg-gray-200 rounded mb-2"></div>
                    <div className="h-20 bg-gray-100 rounded mb-4"></div>
                    <div className="h-20 bg-gray-100 rounded"></div>
                  </div>
                </div>
              ) : currentTest ? (
                <div className="space-y-6">
                  <div className="text-center">
                    <h3 className="text-lg font-semibold">{currentTest.test_name}</h3>
                    <div className="flex items-center justify-center gap-2 mt-2">
                      <Badge className={`${
                        currentTest.winner === 'A' ? 'bg-blue-500' : 
                        currentTest.winner === 'B' ? 'bg-green-500' : 'bg-gray-500'
                      }`}>
                        Winner: Prompt {currentTest.winner}
                      </Badge>
                      <Badge variant="outline">
                        <Cpu className="w-3 h-3 mr-1" />
                        {currentTest.model_used}
                      </Badge>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <Card className={`border-2 ${currentTest.winner === 'A' ? 'border-blue-500 bg-blue-50' : 'border-gray-200'}`}>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm flex items-center">
                          Prompt A
                          {currentTest.winner === 'A' && <CheckCircle className="w-4 h-4 ml-2 text-blue-500" />}
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold text-blue-600">
                          {currentTest.results.score_a}
                        </div>
                        <p className="text-xs text-gray-600 mt-1">Quality Score</p>
                      </CardContent>
                    </Card>

                    <Card className={`border-2 ${currentTest.winner === 'B' ? 'border-green-500 bg-green-50' : 'border-gray-200'}`}>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm flex items-center">
                          Prompt B
                          {currentTest.winner === 'B' && <CheckCircle className="w-4 h-4 ml-2 text-green-500" />}
                        </CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold text-green-600">
                          {currentTest.results.score_b}
                        </div>
                        <p className="text-xs text-gray-600 mt-1">Quality Score</p>
                      </CardContent>
                    </Card>
                  </div>

                  <div>
                    <Label>Confidence Score</Label>
                    <Progress value={currentTest.confidence_score * 100} className="mt-2" />
                    <p className="text-xs text-gray-600 mt-1">
                      {(currentTest.confidence_score * 100).toFixed(1)}% confidence
                    </p>
                  </div>

                  {/* Analysis Details */}
                  {currentTest.results.analysis && (
                    <div className="space-y-2">
                      <Label>Analysis</Label>
                      <div className="text-sm text-gray-600 space-y-1">
                        <p>{currentTest.results.analysis.length_comparison}</p>
                        <p>{currentTest.results.analysis.structure_comparison}</p>
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center py-12 text-gray-500">
                  <Users className="w-12 h-12 mx-auto mb-4 text-gray-300" />
                  <p>Run an A/B test to see results</p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Test History */}
      <Card className="hover:shadow-lg transition-all duration-300">
        <CardHeader>
          <CardTitle className="flex items-center">
            <Activity className="w-5 h-5 mr-2 text-purple-500" />
            Test History
          </CardTitle>
          <CardDescription>Previous A/B test results</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {tests.slice(0, 5).map((test) => (
              <div key={test.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                <div>
                  <h4 className="font-medium">{test.test_name}</h4>
                  <div className="flex items-center gap-2 mt-1">
                    <p className="text-sm text-gray-600">
                      {new Date(test.created_at).toLocaleDateString()}
                    </p>
                    <Badge variant="outline" className="text-xs">
                      <Cpu className="w-3 h-3 mr-1" />
                      {test.model_used}
                    </Badge>
                  </div>
                </div>
                <div className="flex items-center space-x-4">
                  <Badge variant={test.winner === 'A' ? 'default' : test.winner === 'B' ? 'secondary' : 'outline'}>
                    Winner: {test.winner}
                  </Badge>
                  <div className="text-sm text-gray-500">
                    {(test.confidence_score * 100).toFixed(1)}% confidence
                  </div>
                  <ChevronRight className="w-4 h-4 text-gray-400" />
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Performance Analytics Component
const PerformanceAnalytics = () => {
  const [analytics, setAnalytics] = useState(null);
  const [modelPerformance, setModelPerformance] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const [performanceRes, modelRes] = await Promise.all([
        axios.get(`${API}/analytics/performance`),
        axios.get(`${API}/analytics/models`)
      ]);
      setAnalytics(performanceRes.data);
      setModelPerformance(modelRes.data);
    } catch (error) {
      toast.error('Failed to fetch analytics');
      console.error(error);
    }
    setLoading(false);
  };

  if (loading) {
    return (
      <div className="p-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[...Array(6)].map((_, i) => (
            <Card key={i} className="animate-pulse">
              <CardHeader className="h-24 bg-gray-100 rounded-t-lg"></CardHeader>
              <CardContent className="h-16 bg-gray-50"></CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Performance Analytics</h1>
        <p className="text-gray-600 mt-1">Monitor and analyze model performance across different providers</p>
      </div>

      {/* Model Performance Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {modelPerformance.map((model, index) => (
          <Card key={index} className="hover:shadow-lg transition-all duration-300">
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center">
                  <Cpu className="w-5 h-5 mr-2 text-blue-500" />
                  {model.model_name}
                </div>
                <Badge variant="outline">{model.provider}</Badge>
              </CardTitle>
              <CardDescription>{model.total_requests} total requests</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Response Time</span>
                <span className="font-semibold">{model.avg_response_time.toFixed(2)}s</span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Quality Score</span>
                <span className="font-semibold">{model.avg_quality_score.toFixed(1)}/10</span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Success Rate</span>
                <span className="font-semibold">{(model.success_rate * 100).toFixed(1)}%</span>
              </div>
              
              <div className="mt-4">
                <div className="flex justify-between text-sm mb-1">
                  <span>Performance</span>
                  <span>{(model.avg_quality_score * 10).toFixed(0)}%</span>
                </div>
                <Progress value={model.avg_quality_score * 10} className="h-2" />
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Optimization Statistics */}
      {analytics?.optimization_stats && (
        <Card className="hover:shadow-lg transition-all duration-300">
          <CardHeader>
            <CardTitle className="flex items-center">
              <Database className="w-5 h-5 mr-2 text-green-500" />
              Optimization Statistics
            </CardTitle>
            <CardDescription>Template optimization overview</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center">
                <div className="text-3xl font-bold text-blue-600">
                  {analytics.optimization_stats.total_templates}
                </div>
                <p className="text-sm text-gray-600">Total Templates</p>
              </div>
              
              <div className="text-center">
                <div className="text-3xl font-bold text-green-600">
                  {analytics.optimization_stats.optimized_templates}
                </div>
                <p className="text-sm text-gray-600">Optimized Templates</p>
              </div>
              
              <div className="text-center">
                <div className="text-3xl font-bold text-purple-600">
                  {analytics.optimization_stats.avg_optimization_score?.toFixed(1)}
                </div>
                <p className="text-sm text-gray-600">Avg Optimization Score</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

// Main App Component
function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <Toaster position="top-right" richColors />
      <BrowserRouter>
        <div className="flex flex-col lg:flex-row">
          {/* Sidebar Navigation */}
          <nav className="lg:w-64 bg-white shadow-lg lg:min-h-screen">
            <div className="p-6">
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 bg-gradient-to-r from-blue-500 to-purple-500 rounded-lg flex items-center justify-center">
                  <Brain className="w-6 h-6 text-white" />
                </div>
                <div>
                  <h1 className="text-xl font-bold text-gray-900">PromptOptimize</h1>
                  <p className="text-xs text-gray-500">AI-Powered Platform</p>
                </div>
              </div>
            </div>
            
            <div className="px-6 pb-6">
              <nav className="space-y-2">
                <NavLink
                  to="/"
                  className={({ isActive }) =>
                    `flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                      isActive 
                        ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg' 
                        : 'text-gray-600 hover:bg-gray-100'
                    }`
                  }
                >
                  <FileText className="w-5 h-5" />
                  <span className="font-medium">Templates</span>
                </NavLink>
                
                <NavLink
                  to="/genetic"
                  className={({ isActive }) =>
                    `flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                      isActive 
                        ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg' 
                        : 'text-gray-600 hover:bg-gray-100'
                    }`
                  }
                >
                  <Brain className="w-5 h-5" />
                  <span className="font-medium">AI Optimizer</span>
                </NavLink>
                
                <NavLink
                  to="/ab-testing"
                  className={({ isActive }) =>
                    `flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                      isActive 
                        ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg' 
                        : 'text-gray-600 hover:bg-gray-100'
                    }`
                  }
                >
                  <Users className="w-5 h-5" />
                  <span className="font-medium">A/B Testing</span>
                </NavLink>

                <NavLink
                  to="/analytics"
                  className={({ isActive }) =>
                    `flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                      isActive 
                        ? 'bg-gradient-to-r from-blue-500 to-purple-500 text-white shadow-lg' 
                        : 'text-gray-600 hover:bg-gray-100'
                    }`
                  }
                >
                  <BarChart3 className="w-5 h-5" />
                  <span className="font-medium">Analytics</span>
                </NavLink>
              </nav>
            </div>
          </nav>

          {/* Main Content */}
          <main className="flex-1 lg:overflow-hidden">
            <Routes>
              <Route path="/" element={<TemplateLibrary />} />
              <Route path="/genetic" element={<GeneticOptimizer />} />
              <Route path="/ab-testing" element={<ABTesting />} />
              <Route path="/analytics" element={<PerformanceAnalytics />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </div>
  );
}

export default App;